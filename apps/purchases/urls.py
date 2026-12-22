from django.urls import path
from .views import purchase_docs_api, purchase_workspace_view

app_name = "purchases"

urlpatterns = [
    path("portal/", purchase_workspace_view, name="purchase_workspace"),
    path("api/docs/", purchase_docs_api, name="purchase_docs_api"),
]
