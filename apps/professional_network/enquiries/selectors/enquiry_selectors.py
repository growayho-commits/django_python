from apps.professional_network.enquiries.models.enquiry import SkillEnquiry


class EnquirySelector:
    @staticmethod
    def get_sent_and_received(user):
        return (
            SkillEnquiry.objects.filter(sender=user),
            SkillEnquiry.objects.filter(provider_profile__user=user),
        )
