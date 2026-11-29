from apps.professional_network.search_engine.models.search_log import SearchLog


class ProfessionalSearchService:
    @staticmethod
    def log_search(user, query, location):
        if query:
            SearchLog.objects.create(
                user=user if user and user.is_authenticated else None,
                query_text=query,
                location_text=location,
            )
