from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from apps.professional_network.enquiries.selectors.enquiry_selectors import EnquirySelector


@login_required
def inbox_view(request):
    sent, received = EnquirySelector.get_sent_and_received(request.user)
    return render(request, 'enquiries/inbox.html', {'sent': sent, 'received': received})
