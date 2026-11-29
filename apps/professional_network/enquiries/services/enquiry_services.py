from apps.professional_network.enquiries.models.enquiry import SkillEnquiry


class EnquiryService:
    @staticmethod
    def create_enquiry(sender, provider_profile, message):
        return SkillEnquiry.objects.create(sender=sender, provider_profile=provider_profile, message=message)
