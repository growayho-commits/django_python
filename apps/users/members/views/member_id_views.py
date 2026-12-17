from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET

from apps.users.members.models.digital_member_id import (
    DigitalMemberCard,
    normalize_and_validate_member_id,
)


def _get_live_role_badges(user) -> list[dict]:
    badges = [{"label": "Member", "color": "bg-slate-100 text-slate-800"}]
    if getattr(user, "is_superuser", False):
        badges.append({"label": "Superuser", "color": "bg-rose-100 text-rose-800"})
    if hasattr(user, "seller_profile"):
        badges.append({"label": "Seller", "color": "bg-emerald-100 text-emerald-800"})
    if hasattr(user, "merchant_profile"):
        badges.append({"label": "Merchant", "color": "bg-sky-100 text-sky-800"})
    if hasattr(user, "executive_profile"):
        badges.append({"label": "Executive", "color": "bg-amber-100 text-amber-900"})
    if hasattr(user, "professional_profile"):
        badges.append({"label": "Service Provider", "color": "bg-indigo-100 text-indigo-800"})
    return badges


@login_required
@require_GET
def my_digital_member_card_view(request):
    card = DigitalMemberCard.get_or_issue(request.user, "IN")
    verify_url = request.build_absolute_uri(f"/api/v1/users/members/m/{card.display_id}/")
    roles = _get_live_role_badges(request.user)
    display_name = (request.user.get_full_name() or request.user.username or request.user.email or "Brovex Member").strip()
    return render(request, "members/digital_member_card.html", {
        "card": card,
        "display_name": display_name,
        "verify_url": verify_url,
        "role_badges": roles,
    })


@require_GET
def public_member_verify_view(request, member_id: str):
    norm = normalize_and_validate_member_id(member_id)
    if not norm:
        return render(request, "members/public_member_verify.html", {"invalid": True, "raw_id": member_id}, status=404)
    card = get_object_or_404(DigitalMemberCard.objects.select_related("user"), member_id=norm)
    roles = _get_live_role_badges(card.user)
    display_name = (card.user.get_full_name() or card.user.username or "Brovex Member").strip()
    return render(request, "members/public_member_verify.html", {
        "invalid": False,
        "card": card,
        "display_name": display_name,
        "role_badges": roles,
    })


@login_required
@require_GET
def pos_lookup_member_api(request):
    q = (request.GET.get("q") or "").strip()
    if not q:
        return JsonResponse({"ok": False, "error": "Empty query"}, status=400)
    norm = normalize_and_validate_member_id(q)
    card = DigitalMemberCard.objects.select_related("user").filter(member_id=norm).first() if norm else None
    if not card:
        return JsonResponse({"ok": False, "is_member_id": bool(norm), "error": "No matching Member ID found."})
    name = (card.user.get_full_name() or card.user.username or "Brovex Member").strip()
    return JsonResponse({
        "ok": True,
        "is_member_id": True,
        "member_id": card.display_id,
        "name": name,
        "status": card.status,
        "member_since": card.member_since_year,
        "roles": [r["label"] for r in _get_live_role_badges(card.user)],
    })
