from django.conf import settings
from django.db import models


class PluginToggle(models.Model):
    """Per-user swappable plugin slot state (80/20 Architecture)."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="brovex_plugin_toggles",
    )
    slot = models.CharField(max_length=40, db_index=True)
    plugin_key = models.CharField(max_length=60, default="")
    is_enabled = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("owner", "slot")
        ordering = ["slot"]

    def __str__(self):
        return f"{self.owner_id}:{self.slot}={self.plugin_key}({'ON' if self.is_enabled else 'OFF'})"
