from apps.professional_network.ratings.models.review import SkillRating


class SkillRatingService:
    @staticmethod
    def create_rating(enquiry, customer, stars, feedback):
        return SkillRating.objects.create(
            enquiry=enquiry,
            customer=customer,
            provider_profile=enquiry.provider_profile,
            stars=int(stars),
            feedback=feedback,
        )
