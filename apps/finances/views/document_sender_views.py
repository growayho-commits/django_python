from email.utils import formataddr
from django.shortcuts import redirect, render
from django.core.mail import get_connection
from django.contrib import messages
import json
import re
from urllib.parse import quote
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from apps.finances.taxes.models.document_sender_models import (
    DocumentEmailTemplate,
    DocumentShareLog,
    SenderEmailProfile,
)

DEFAULT_TEMPLATES = {
    "QUOTATION": (
        "Quotation {doc_number} from {seller_name}",
        "Hello {party_name},\n\nPlease find your quotation {doc_number} from {seller_name}. You can view or download the PDF using the link below.\n\nWarm regards,\n{seller_name}",
    ),
    "SALES_ORDER": (
        "Sales Order {doc_number} from {seller_name}",
        "Hello {party_name},\n\nYour sales order {doc_number} with {seller_name} is confirmed. View or download the PDF below.\n\nWarm regards,\n{seller_name}",
    ),
    "DELIVERY_CHALLAN": (
        "Delivery Challan {doc_number} from {seller_name}",
        "Hello {party_name},\n\nPlease find Delivery Challan {doc_number} from {seller_name}.\n\nWarm regards,\n{seller_name}",
    ),
    "INVOICE": (
        "Tax Invoice {doc_number} from {seller_name}",
        "Hello {party_name},\n\nThank you for your business! Please find invoice {doc_number} from {seller_name}. Use the link below to view or download the PDF.\n\nWarm regards,\n{seller_name}",
    ),
    "STATEMENT": (
        "Account Statement from {seller_name}",
        "Hello {party_name},\n\nPlease find your account statement from {seller_name} below.\n\nWarm regards,\n{seller_name}",
    ),
}


def _clean_phone(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 10:
        return "91" + digits
    return digits


def _parse_email_list(raw) -> list[str]:
    if isinstance(raw, list):
        candidates = raw
    else:
        candidates = re.split(r"[,;\s]+", str(raw or ""))
    seen = set()
    result = []
    for item in candidates:
        email = str(item or "").strip()
        if email and "@" in email and "." in email.split("@")[-1]:
            key = email.lower()
            if key not in seen:
                seen.add(key)
                result.append(email)
    return result


def _safe_render(template_text: str, ctx: dict) -> str:
    def _replace(match):
        key = match.group(1)
        return str(ctx.get(key, match.group(0)))
    return re.sub(r"\{([a-zA-Z0-9_]+)\}", _replace, template_text or "")


def _format_from_email(display_name: str, base_email: str) -> str:
    clean_base = (base_email or "").strip()
    clean_name = " ".join((display_name or "").split())
    if not clean_name or "@" in clean_name or clean_name.lower() == clean_base.lower():
        return clean_base
    return formataddr((clean_name, clean_base))


@login_required
@require_POST
def erp_send_document_api(request):
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON body."}, status=400)

    channel = (data.get("channel") or "WHATSAPP").upper()
    doc_type = (data.get("doc_type") or "INVOICE").upper()
    try:
        doc_id = int(data.get("doc_id") or 0)
    except (TypeError, ValueError):
        doc_id = 0

    doc_number = (data.get("doc_number") or f"{doc_type}-{doc_id or 'NEW'}").strip()
    party_name = (data.get("party_name") or "Customer").strip()
    seller_name = (data.get("seller_name") or getattr(request.user, "username", "") or "Brovex Seller").strip()
    amount_display = str(data.get("amount_display") or "").strip()
    pdf_print_url = (data.get("pdf_print_url") or "").strip()
    recipient_raw = (data.get("recipient") or "").strip()

    profile, _ = SenderEmailProfile.objects.get_or_create(
        owner=request.user,
        defaults={
            "sender_display_name": seller_name,
            "reply_to_email": getattr(request.user, "email", "") or "",
        },
    )

    if channel == "WHATSAPP":
        # Strict minimal rule: EITHER PDF OR LINK (never both, zero message body)
        share_mode = (data.get("share_mode") or profile.last_whatsapp_mode or "LINK").upper()
        if share_mode not in {"PDF", "LINK"}:
            share_mode = "LINK"
        profile.last_whatsapp_mode = share_mode
        profile.save(update_fields=["last_whatsapp_mode", "updated_at"])

        log = DocumentShareLog.objects.create(
            owner=request.user,
            sent_by=request.user,
            doc_type=doc_type,
            doc_id=doc_id,
            doc_number=doc_number,
            party_name=party_name,
            seller_name=seller_name,
            channel="WHATSAPP",
            share_mode=share_mode,
            recipients=recipient_raw,
            amount_display=amount_display,
            pdf_print_url=pdf_print_url,
            status="SENT",
        )
        share_url = request.build_absolute_uri(f"/api/v1/finances/d/{log.share_token}/")
        pdf_abs = request.build_absolute_uri(pdf_print_url) if pdf_print_url.startswith("/") else (pdf_print_url or share_url)
        target_payload = pdf_abs if share_mode == "PDF" else share_url
        phone = _clean_phone(recipient_raw)
        wa_url = f"https://wa.me/{phone}?text={quote(target_payload)}" if phone else f"https://wa.me/?text={quote(target_payload)}"
        return JsonResponse({
            "ok": True,
            "channel": "WHATSAPP",
            "share_mode": share_mode,
            "share_url": share_url,
            "pdf_url": pdf_abs,
            "filename": log.smart_pdf_filename,
            "wa_url": wa_url,
            "status": log.status,
            "message": f"WhatsApp {share_mode} ready ({log.smart_pdf_filename})" if share_mode == "PDF" else "WhatsApp Link ready",
        })

    # EMAIL: Multi-recipient To/CC + Display Name + Reply-To + Safe Template Render
    to_list = _parse_email_list(data.get("to") or recipient_raw)
    if not to_list:
        return JsonResponse({"ok": False, "error": "Please enter at least one valid recipient email address."}, status=400)

    cc_list = _parse_email_list(data.get("cc") or "")
    if profile.cc_owner_email and getattr(request.user, "email", ""):
        owner_email = request.user.email.strip()
        if owner_email.lower() not in {e.lower() for e in cc_list + to_list}:
            cc_list.append(owner_email)

    tpl_obj = DocumentEmailTemplate.objects.filter(owner=request.user, doc_type=doc_type).first()
    def_subj, def_body = DEFAULT_TEMPLATES.get(doc_type, DEFAULT_TEMPLATES["INVOICE"])
    ctx = {
        "doc_number": doc_number,
        "seller_name": seller_name,
        "party_name": party_name,
        "amount_display": amount_display,
    }
    raw_subject = data.get("subject") or (tpl_obj.subject if tpl_obj else def_subj)
    raw_body = data.get("body_text") or (tpl_obj.body_text if tpl_obj else def_body)
    subject = _safe_render(raw_subject, ctx)
    body = _safe_render(raw_body, ctx)

    if data.get("save_as_default"):
        DocumentEmailTemplate.objects.update_or_create(
            owner=request.user,
            doc_type=doc_type,
            defaults={"subject": raw_subject, "body_text": raw_body},
        )

    log = DocumentShareLog.objects.create(
        owner=request.user,
        sent_by=request.user,
        doc_type=doc_type,
        doc_id=doc_id,
        doc_number=doc_number,
        party_name=party_name,
        seller_name=seller_name,
        channel="EMAIL",
        share_mode="EMAIL",
        recipients=", ".join(to_list),
        amount_display=amount_display,
        pdf_print_url=pdf_print_url,
        status="SENT",
    )
    share_url = request.build_absolute_uri(f"/api/v1/finances/d/{log.share_token}/")
    full_body = f"{body}\n\nView / Download PDF: {share_url}\n"
    connection, base_from, active_tier = _resolve_sender_connection(profile)
    from_email = _format_from_email(profile.sender_display_name or seller_name, base_from)
    reply_to = [profile.reply_to_email] if profile.reply_to_email else None

    try:
        msg = EmailMessage(
            subject=subject,
            body=full_body,
            from_email=from_email,
            to=to_list,
            reply_to=reply_to,
            cc=cc_list or None,
            connection=connection,
        )
        msg.send(fail_silently=False)
        return JsonResponse({
            "ok": True,
            "channel": "EMAIL",
            "share_url": share_url,
            "filename": log.smart_pdf_filename,
            "status": "SENT",
            "message": f"Sent to {', '.join(to_list)}",
        })
    except Exception as exc:
        log.status = "FAILED"
        log.error_message = str(exc)[:250]
        log.save(update_fields=["status", "error_message"])
        return JsonResponse({
            "ok": False,
            "share_url": share_url,
            "error": f"Email delivery failed: {str(exc)[:120]}. You can copy the link or retry.",
        }, status=502)


@require_GET
def public_document_share_view(request, token: str):
    log = get_object_or_404(DocumentShareLog, share_token=token)
    if not log.viewed_at:
        log.viewed_at = timezone.now()
        log.status = "VIEWED"
        log.save(update_fields=["viewed_at", "status"])
    return render(request, "finances/public_document_share.html", {"doc_log": log})


@login_required
@require_GET
def erp_document_share_logs_api(request):
    logs = DocumentShareLog.objects.filter(owner=request.user)[:30]
    items = [
        {
            "id": x.pk,
            "doc_type": x.doc_type,
            "doc_number": x.doc_number,
            "party_name": x.party_name,
            "channel": x.channel,
            "share_mode": x.share_mode,
            "recipients": x.recipients,
            "status": x.status,
            "share_url": request.build_absolute_uri(f"/api/v1/finances/d/{x.share_token}/"),
            "filename": x.smart_pdf_filename,
            "created_at": x.created_at.strftime("%d %b %Y, %I:%M %p"),
            "viewed_at": x.viewed_at.strftime("%d %b %Y, %I:%M %p") if x.viewed_at else "",
        }
        for x in logs
    ]
    profile = SenderEmailProfile.objects.filter(owner=request.user).first()
    return JsonResponse({
        "ok": True,
        "last_whatsapp_mode": profile.last_whatsapp_mode if profile else "LINK",
        "logs": items,
    })


def _resolve_sender_connection(profile):
    """Return (connection, base_from_email, active_tier). Falls back to Brovex Tier 1 SMTP."""
    default_from = (
        getattr(settings, "DEFAULT_FROM_EMAIL", None)
        or getattr(settings, "EMAIL_HOST_USER", None)
        or "docs@brovex.in"
    )
    if (
        profile
        and profile.tier == "tier2"
        and profile.custom_smtp_host
        and profile.custom_smtp_user
        and profile.custom_smtp_password
    ):
        port = int(profile.custom_smtp_port or 587)
        conn = get_connection(
            backend="django.core.mail.backends.smtp.EmailBackend",
            host=profile.custom_smtp_host.strip(),
            port=port,
            username=profile.custom_smtp_user.strip(),
            password=profile.custom_smtp_password,
            use_tls=(port != 465),
            use_ssl=(port == 465),
            timeout=15,
        )
        return conn, profile.custom_smtp_user.strip(), "tier2"
    return None, default_from, "tier1"


@login_required
def sender_settings_portal(request):
    """Optional Zoho-style Email & WhatsApp sender settings for Seller / Merchant / Superuser."""
    profile, _ = SenderEmailProfile.objects.get_or_create(
        owner=request.user,
        defaults={
            "sender_display_name": (request.user.get_full_name() or request.user.email or "").strip()[:120],
            "reply_to_email": (getattr(request.user, "email", "") or "").strip(),
            "last_whatsapp_mode": "LINK",
        },
    )

    if request.method == "POST":
        action = (request.POST.get("action") or "save").strip()

        if action == "clear_smtp":
            profile.tier = "tier1"
            profile.custom_smtp_host = ""
            profile.custom_smtp_port = 587
            profile.custom_smtp_user = ""
            profile.custom_smtp_password = ""
            profile.save()
            messages.success(request, "Switched back to Brovex Default Email (Tier 1).")
            return redirect("finances:sender_settings_portal")

        if action == "test_email":
            target_email = (request.POST.get("test_to") or profile.reply_to_email or getattr(request.user, "email", "")).strip()
            if not target_email:
                messages.error(request, "Please enter a valid test recipient email.")
                return redirect("finances:sender_settings_portal")
            conn, base_from, active_tier = _resolve_sender_connection(profile)
            from_email = _format_from_email(profile.sender_display_name or "Brovex", base_from)
            reply_to = [profile.reply_to_email] if profile.reply_to_email else None
            try:
                EmailMessage(
                    subject="Brovex Sender Test Email",
                    body=(
                        f"Your Brovex Email Sender ({active_tier.upper()}) is working!\n"
                        f"From: {from_email}\n"
                        f"Reply-To: {profile.reply_to_email or base_from}\n"
                    ),
                    from_email=from_email,
                    to=[target_email],
                    reply_to=reply_to,
                    connection=conn,
                ).send(fail_silently=False)
                messages.success(request, f"Test email sent to {target_email} via {active_tier.upper()}.")
            except Exception as exc:
                messages.error(request, f"Test email failed: {str(exc)[:180]}")
            return redirect("finances:sender_settings_portal")

        # Save settings (optional Tier 2 SMTP)
        profile.sender_display_name = (request.POST.get("sender_display_name") or "").strip()[:120]
        profile.reply_to_email = (request.POST.get("reply_to_email") or "").strip()
        wa_mode = (request.POST.get("last_whatsapp_mode") or "LINK").upper()
        profile.last_whatsapp_mode = wa_mode if wa_mode in ("LINK", "PDF") else "LINK"
        profile.cc_owner_email = request.POST.get("cc_owner_email") == "on"

        requested_tier = (request.POST.get("tier") or "tier1").strip().lower()
        host = (request.POST.get("custom_smtp_host") or "").strip()[:150]
        user = (request.POST.get("custom_smtp_user") or "").strip()[:150]
        raw_port = (request.POST.get("custom_smtp_port") or "587").strip()
        try:
            port = int(raw_port) if 1 <= int(raw_port) <= 65535 else 587
        except ValueError:
            port = 587
        new_pass = request.POST.get("custom_smtp_password") or ""

        profile.custom_smtp_host = host
        profile.custom_smtp_port = port
        profile.custom_smtp_user = user
        if new_pass:
            profile.custom_smtp_password = new_pass.replace(" ", "")

        if requested_tier == "tier2" and profile.custom_smtp_host and profile.custom_smtp_user and profile.custom_smtp_password:
            profile.tier = "tier2"
        else:
            profile.tier = "tier1"
            if requested_tier == "tier2":
                messages.warning(request, "Saved as Tier 1 (Brovex Default). Fill Host, Email & Password to activate Own SMTP.")

        profile.save()
        messages.success(request, "Email & WhatsApp sender settings saved.")
        return redirect("finances:sender_settings_portal")

    has_saved_password = bool(profile.custom_smtp_password)
    return render(
        request,
        "finances/sender_settings.html",
        {
            "profile": profile,
            "has_saved_password": has_saved_password,
            "default_from_email": getattr(settings, "DEFAULT_FROM_EMAIL", None) or getattr(settings, "EMAIL_HOST_USER", None) or "docs@brovex.in",
        },
    )
