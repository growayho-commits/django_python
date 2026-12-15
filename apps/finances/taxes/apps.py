from django.apps import AppConfig


class TaxesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.finances.taxes'

    def ready(self):
        import apps.finances.taxes.signals  # noqa
