from django.urls import path
from .views import purchase_docs_api, purchase_form_view, purchase_workspace_view

app_name = "purchases"

urlpatterns = [
    path("portal/", purchase_workspace_view, name="purchase_workspace"),
    path("portal/new/", purchase_form_view, name="purchase_new"),
    path("portal/<int:pk>/edit/", purchase_form_view, name="purchase_edit"),
    path("api/docs/", purchase_docs_api, name="purchase_docs_api"),
]
