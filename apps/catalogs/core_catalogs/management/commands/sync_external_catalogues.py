from django.core.management.base import BaseCommand
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.services.catalogue_onboarding_service import sync_catalogue_from_external_url


class Command(BaseCommand):
    help = "Sync price and description for catalogues linked to external_source_url."

    def handle(self, *args, **options):
        ok_count = 0
        for cat in CoreCatalogProfile.objects.exclude(external_source_url=""):
            try:
                if sync_catalogue_from_external_url(cat):
                    ok_count += 1
            except Exception:
                pass
        self.stdout.write(self.style.SUCCESS(f"Synced {ok_count} external catalogue(s)."))
