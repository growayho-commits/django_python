import shutil
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from apps.catalogs.core_catalogs.models import CoreCatalogProfile
from apps.finances.taxes.models.accounting_models import JournalEntry
from apps.marketing_leads.orders.models.order_profile import OrderProfile
from apps.professional_network.profiles.models import ProfessionalProfile
from apps.users.sellers.models.seller_addons import POSBill
class Command(BaseCommand):
    help = "Reset all demo users, catalogues, services, orders & media while keeping Superuser & Master Categories."

    def add_arguments(self, parser):
        parser.add_argument("--confirm", action="store_true")

    def handle(self, *args, **opts):
        if not opts["confirm"]:
            self.stderr.write("Pass --confirm to execute live cleanup.")
            return
        U = get_user_model()
        OrderProfile.objects.all().delete()
        POSBill.objects.all().delete()
        JournalEntry.objects.all().delete()
        CoreCatalogProfile.objects.all().delete()
        ProfessionalProfile.objects.all().delete()
        U.objects.filter(is_superuser=False).delete()
        for d in ("media/catalogues", "media/services"):
            shutil.rmtree(d, ignore_errors=True)
        print("CLEAN_DONE Users:", list(U.objects.values_list("email", "is_superuser")), "Catalogues:", CoreCatalogProfile.objects.count(), "Services:", ProfessionalProfile.objects.count(), "Orders:", OrderProfile.objects.count())
