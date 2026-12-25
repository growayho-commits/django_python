from django.urls import path
from .views import manufacturing_api, manufacturing_form_view, manufacturing_workspace_view

app_name = "manufacturing"

urlpatterns = [
    path("portal/", manufacturing_workspace_view, name="manufacturing_workspace"),
    path("portal/new/", manufacturing_form_view, name="manufacturing_new"),
    path("api/data/", manufacturing_api, name="manufacturing_api"),
]
