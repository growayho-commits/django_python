from django.apps import AppConfig

class SellersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.users.sellers'

    def ready(self):
        import apps.users.sellers.signals  # noqa: F401
