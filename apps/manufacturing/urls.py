from django.urls import path
from .views import manufacturing_workspace_view

app_name = "manufacturing"

urlpatterns = [
    path("portal/", manufacturing_workspace_view, name="manufacturing_workspace"),
]
