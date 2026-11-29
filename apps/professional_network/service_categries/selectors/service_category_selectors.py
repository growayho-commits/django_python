from apps.professional_network.service_categries.models.service_categries_model import (
    ServiceAttribute,
    ServiceCategory,
    ServiceListing,
    ServiceVariationPlan,
)


class ServiceCategorySelector:
    @staticmethod
    def all_categories(): return ServiceCategory.objects.all()

    @staticmethod
    def all_attributes(): return ServiceAttribute.objects.all()

    @staticmethod
    def all_listings(): return ServiceListing.objects.all()

    @staticmethod
    def all_plans(): return ServiceVariationPlan.objects.all()
