from django.urls import path
from .views import manufacturing_api, manufacturing_workspace_view

app_name = "manufacturing"

urlpatterns = [
    path("portal/", manufacturing_workspace_view, name="manufacturing_workspace"),
    path("api/data/", manufacturing_api, name="manufacturing_api"),
]
