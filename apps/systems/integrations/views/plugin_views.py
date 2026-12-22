import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from apps.common.plugins import PLUGIN_SLOTS, get_user_plugin_state
from apps.systems.integrations.models.plugin_toggle import PluginToggle


@login_required
def plugin_manager_view(request):
    if request.method == "POST":
        try:
            payload = json.loads(request.body.decode("utf-8") or "{}")
        except Exception:
            return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)
        slot = payload.get("slot", "")
        if slot not in PLUGIN_SLOTS:
            return JsonResponse({"ok": False, "error": "Unknown plugin slot"}, status=400)
        is_enabled = bool(payload.get("is_enabled", True))
        variant = payload.get("plugin_key") or PLUGIN_SLOTS[slot]["default_variant"]
        PluginToggle.objects.update_or_create(
            owner=request.user,
            slot=slot,
            defaults={"is_enabled": is_enabled, "plugin_key": variant},
        )
        return JsonResponse({"ok": True, "slot": slot, "is_enabled": is_enabled})

    slots = []
    for slot_key, meta in PLUGIN_SLOTS.items():
        st = get_user_plugin_state(request.user, slot_key)
        slots.append({
            "slot": slot_key,
            "label": meta["label"],
            "icon": meta["icon"],
            "color": meta["color"],
            "enabled": st["enabled"],
            "variant": st["variant"],
            "variants": meta["variants"],
        })
    return render(request, "integrations/plugin_manager.html", {"slots": slots})
