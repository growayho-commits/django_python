from django.shortcuts import render
from apps.professional_network.search_engine.selectors.search_selectors import ProfessionalSearchSelector
from apps.professional_network.search_engine.services.search_services import ProfessionalSearchService


def directory_home_view(request):
    profiles = ProfessionalSearchSelector.get_available_top(10)
    return render(request, 'search_engine/directory_home.html', {'profiles': profiles})


def professional_search_view(request):
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    ProfessionalSearchService.log_search(request.user, query, location)
    profiles = ProfessionalSearchSelector.search_available(query=query, location=location)
    return render(request, 'search_engine/search_results.html', {'profiles': profiles, 'query': query, 'location': location})
