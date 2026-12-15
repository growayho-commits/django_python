from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from apps.professional_network.enquiries.models.enquiry import SkillEnquiry
from apps.professional_network.ratings.services.rating_services import SkillRatingService


@login_required
def create_rating_view(request, enquiry_id=None):
    enquiry = get_object_or_404(SkillEnquiry, id=enquiry_id, sender=request.user)
    if request.method == 'POST':
        SkillRatingService.create_rating(
            enquiry=enquiry,
            customer=request.user,
            stars=request.POST.get('stars'),
            feedback=request.POST.get('feedback', ''),
        )
        return redirect('professional_network:enquiries:inbox')
    return render(request, 'ratings/review_form.html', {'enquiry': enquiry})
