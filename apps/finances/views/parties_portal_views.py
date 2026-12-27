import json
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from apps.finances.taxes.models.document_sender_models import CustomerContactPerson
from apps.finances.taxes.models.erp_models import ERPParty


@login_required
def parties_portal_view(request):
    return render(
        request,
        "finances/parties_workspace.html",
        {
            "page_title": "Parties (Customer / Vendor)",
            "active_nav": "parties",
        },
    )


def _save_party_contacts(owner, old_name, new_name, raw_json):
    if raw_json is None:
        return
    try:
        items = json.loads(raw_json or "[]")
    except Exception:
        return
    if not isinstance(items, list):
        return
    names_to_clear = {n for n in [old_name, new_name] if n}
    for n in names_to_clear:
        CustomerContactPerson.objects.filter(owner=owner, party_name__iexact=n).delete()
    for row in items:
        if not isinstance(row, dict):
            continue
        cname = str(row.get("name") or "").strip()[:120]
        cphone = str(row.get("whatsapp_number") or row.get("phone") or "").strip()[:24]
        cemail = str(row.get("email") or "").strip()[:254]
        if not (cname or cphone or cemail):
            continue
        CustomerContactPerson.objects.create(
            owner=owner,
            party_name=new_name[:180],
            name=cname or new_name[:120],
            whatsapp_number=cphone,
            email=cemail,
            is_primary=bool(row.get("is_primary")),
        )


@login_required
def party_form_view(request, pk=None):
    party = get_object_or_404(ERPParty, owner=request.user, pk=pk) if pk else None
    if request.method == "POST":
        old_name = party.name if party else ""
        name = (request.POST.get("name") or "").strip()
        if not name:
            messages.error(request, "Party name is required.")
            return render(request, "finances/party_form.html", {"party": party, "page_title": "Party Form"})
        gstin = (request.POST.get("gstin") or "").strip().upper()[:20]
        billing = (request.POST.get("billing_address") or "").strip()
        same_addr = bool(request.POST.get("same_as_billing"))
        shipping = billing if same_addr else (request.POST.get("shipping_address") or "").strip()
        vals = dict(
            name=name[:160],
            party_role=(request.POST.get("party_role") or "BOTH").upper(),
            phone=(request.POST.get("phone") or "").strip()[:30],
            email=(request.POST.get("email") or "").strip(),
            gstin=gstin,
            gst_treatment=(request.POST.get("gst_treatment") or ("REGULAR" if gstin else "UNREGISTERED")).upper(),
            place_of_supply=(request.POST.get("place_of_supply") or (gstin[:2] if len(gstin) >= 2 else "33")).strip()[:4],
            is_msme=bool(request.POST.get("is_msme")),
            udyam_number=(request.POST.get("udyam_number") or "").strip()[:40],
            tds_section=(request.POST.get("tds_section") or "").strip()[:16],
            tds_rate=Decimal(str(request.POST.get("tds_rate") or 0)),
            payment_terms_days=int(request.POST.get("payment_terms_days") or 30),
            credit_limit=Decimal(str(request.POST.get("credit_limit") or 0)),
            opening_balance=Decimal(str(request.POST.get("opening_balance") or 0)),
            billing_address=billing,
            shipping_address=shipping,
        )
        if party:
            for k, v in vals.items():
                setattr(party, k, v)
            party.save()
            messages.success(request, f"Party '{party.name}' updated.")
        else:
            party = ERPParty.objects.create(owner=request.user, **vals)
            messages.success(request, f"Party '{party.name}' created.")
        _save_party_contacts(request.user, old_name, party.name, request.POST.get("contacts_json"))
        return redirect("/api/v1/finances/portal/parties/")
    contacts = (
        list(
            CustomerContactPerson.objects.filter(
                owner=request.user, party_name__iexact=party.name
            )
            .order_by("-is_primary", "id")
            .values("name", "whatsapp_number", "email", "is_primary")
        )
        if party
        else []
    )
    return render(
        request,
        "finances/party_form.html",
        {
            "party": party,
            "contacts_json": json.dumps(contacts),
            "page_title": f"Edit Party · {party.name}" if party else "New Party (Customer / Vendor)",
            "active_nav": "parties",
        },
    )
