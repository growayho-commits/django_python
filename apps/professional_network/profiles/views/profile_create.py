from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from apps.professional_network.profiles.services.profile_services import ProfessionalProfileService


@login_required
def create_profile_view(request):
    if request.method == 'POST':
        ProfessionalProfileService.create_profile_with_availability(
            user=request.user,
            skill_title=request.POST.get('skill_title'),
            hsn_service_code=request.POST.get('hsn_service_code'),
            description=request.POST.get('description'),
            experience_years=request.POST.get('experience_years', 0),
            city=request.POST.get('city'),
            pincode=request.POST.get('pincode'),
            working_hours=request.POST.get('working_hours', '9:00 AM - 6:00 PM'),
        )
        return redirect('professional_network:search_engine:search_results')
    return render(request, 'profiles/create_skill.html')
