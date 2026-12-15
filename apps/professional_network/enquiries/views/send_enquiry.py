from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from apps.professional_network.enquiries.services.enquiry_services import EnquiryService
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile


@login_required
def send_enquiry_view(request, profile_id=None):
    profile = get_object_or_404(ProfessionalProfile, id=profile_id)
    if request.method == 'POST':
        EnquiryService.create_enquiry(request.user, profile, request.POST.get('message'))
        return redirect('professional_network:enquiries:inbox')
    return render(request, 'enquiries/send_modal.html', {'profile': profile})
