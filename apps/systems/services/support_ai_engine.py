import json
import os
import re
import urllib.request
from django.apps import apps
from django.core.cache import cache
from django.db.models.signals import post_delete, post_save

FAQ_CACHE_KEY = "brovex_support_faq_rag_v1"


def invalidate_faq_cache(**kwargs):
    cache.delete(FAQ_CACHE_KEY)


def register_faq_autosync_signals():
    try:
        FAQProfile = apps.get_model("faqs", "FAQProfile")
        post_save.connect(invalidate_faq_cache, sender=FAQProfile, dispatch_uid="brovex_faq_sync_save")
        post_delete.connect(invalidate_faq_cache, sender=FAQProfile, dispatch_uid="brovex_faq_sync_del")
    except Exception:
        pass


def get_cached_faqs():
    data = cache.get(FAQ_CACHE_KEY)
    if data is not None:
        return data
    items = []
    try:
        FAQProfile = apps.get_model("faqs", "FAQProfile")
        for f in FAQProfile.objects.all()[:100]:
            q = (getattr(f, "question", "") or getattr(f, "title", "") or "").strip()
            a = (getattr(f, "answer", "") or getattr(f, "content", "") or "").strip()
            if q and a:
                items.append({"q": q, "a": a})
    except Exception:
        pass
    cache.set(FAQ_CACHE_KEY, items, 3600)
    return items


def search_faq_rag(query: str):
    tokens = {t for t in re.findall(r"[a-zA-Z0-9]{3,}", (query or "").lower())}
    if not tokens:
        return None, []
    scored = []
    for item in get_cached_faqs():
        hay = (item["q"] + " " + item["a"]).lower()
        hits = sum(1 for t in tokens if t in hay)
        if hits:
            scored.append((hits, item))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        return None, []
    best_hits, best = scored[0]
    direct = best["a"] if best_hits >= max(2, len(tokens) // 2 + 1) else None
    return direct, [x[1] for x in scored[:2]]


def get_live_user_context(user) -> dict:
    if not user or not getattr(user, "is_authenticated", False):
        return {}
    ctx = {"email": getattr(user, "email", "")}
    try:
        OrderProfile = apps.get_model("orders", "OrderProfile")
        orders = list(
            OrderProfile.objects.filter(user=user)
            .order_by("-id")
            .values("order_number", "status", "total_amount")[:3]
        )
        if orders:
            ctx["recent_orders"] = [
                {**o, "total_amount": float(o["total_amount"] or 0)} for o in orders
            ]
    except Exception:
        pass
    try:
        RoleUpgradeRequest = apps.get_model("superusers", "RoleUpgradeRequest")
        rr = RoleUpgradeRequest.objects.filter(user=user).order_by("-id").values("requested_role", "status").first()
        if rr:
            ctx["latest_role_request"] = rr
    except Exception:
        pass
    try:
        ExecutiveProfile = apps.get_model("executives", "ExecutiveProfile")
        if getattr(user, "is_superuser", False) or ExecutiveProfile.objects.filter(user=user, is_active_agent=True).exists():
            from apps.finances.commissions.services.executive_incentive_service import ExecutiveIncentiveService
            ctx["executive_wallet"] = ExecutiveIncentiveService.get_wallet_summary(user).get("capacity")
    except Exception:
        pass
    return ctx


def call_openweight_llm(query: str, role: str, faq_snippets: list, live_ctx: dict, transcript: str = "") -> str | None:
    base_url = os.environ.get("SUPPORT_LLM_BASE_URL", "").strip().rstrip("/")
    api_key = os.environ.get("SUPPORT_LLM_API_KEY", "").strip()
    model = os.environ.get("SUPPORT_LLM_MODEL", "Qwen/Qwen2.5-7B-Instruct").strip()
    if not base_url or not api_key:
        return None

    sys_prompt = (
        "You are Brovex Support AI (https://brovex.in). Reply concisely and warmly in the user's language "
        "(Tamil, Tanglish, or English). Use ONLY the grounded FAQ snippets and Live User Context below; never invent order numbers or prices.\n"
        f"User Role: {role}\n"
        f"FAQ Context: {json.dumps(faq_snippets, ensure_ascii=False)}\n"
        f"Live User DB Context: {json.dumps(live_ctx, ensure_ascii=False)}"
    )
    messages = [{"role": "system", "content": sys_prompt}]
    if transcript:
        messages.append({"role": "user", "content": f"Recent chat:\n{transcript}"})
    messages.append({"role": "user", "content": query})

    try:
        req = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=json.dumps({"model": model, "messages": messages, "temperature": 0.3, "max_tokens": 350}).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return (data["choices"][0]["message"]["content"] or "").strip() or None
    except Exception:
        return None
