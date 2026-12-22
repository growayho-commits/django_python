"""Brovex 80/20 Swappable Slot-Based Plugin Registry.
Core (80%): users, common, catalogs, inventories, purchases, finances, logistics,
marketing_leads, customer_supports, systems, and basic professional_network directory.
Plugins (20%): Swappable slots (manufacturing, service_desk, and future industry plugins).
"""
from django.apps import apps

PLUGIN_SLOTS = {
    "manufacturing": {
        "label": "Manufacturing (BOM & Job Work)",
        "icon": "fa-industry",
        "color": "amber",
        "default_enabled": True,
        "default_variant": "mfg_base",
        "variants": [
            {"key": "mfg_base", "label": "Base BOM & Job Work", "live": True},
            {"key": "mfg_garment", "label": "Garment / Textile (CMT & Size/Color)", "live": False},
            {"key": "mfg_chemical", "label": "Chemical (Batch, Formula % & Expiry)", "live": False},
            {"key": "mfg_engineering", "label": "Engineering (Drawing Rev & Routing)", "live": False},
        ],
    },
    "service_desk": {
        "label": "Service Desk (Warranty, AMC & Calls)",
        "icon": "fa-screwdriver-wrench",
        "color": "teal",
        "default_enabled": True,
        "default_variant": "service_desk_base",
        "variants": [
            {"key": "service_desk_base", "label": "Base Installation, Warranty & AMC", "live": True},
            {"key": "service_appliance", "label": "Appliance / AC / RO / Solar AMC", "live": False},
            {"key": "service_garage", "label": "Auto Garage Job Card", "live": False},
        ],
    },
}


def get_user_plugin_state(user, slot: str) -> dict:
    meta = PLUGIN_SLOTS.get(slot)
    if not meta:
        return {"enabled": False, "variant": ""}
    if not user or not user.is_authenticated:
        return {"enabled": False, "variant": meta["default_variant"]}
    if getattr(user, "is_superuser", False):
        return {"enabled": True, "variant": meta["default_variant"]}
    try:
        PluginToggle = apps.get_model("integrations", "PluginToggle")
        row = PluginToggle.objects.filter(owner=user, slot=slot).first()
        if row:
            return {"enabled": bool(row.is_enabled), "variant": row.plugin_key or meta["default_variant"]}
    except Exception:
        pass
    return {"enabled": bool(meta["default_enabled"]), "variant": meta["default_variant"]}


def is_plugin_enabled(user, slot: str) -> bool:
    return bool(get_user_plugin_state(user, slot).get("enabled", False))
