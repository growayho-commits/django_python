from django.urls import path
from .views import manufacturing_api, manufacturing_form_view, manufacturing_workspace_view

app_name = "manufacturing"

urlpatterns = [
    path("portal/", manufacturing_workspace_view, name="manufacturing_workspace"),
    path("portal/new/", manufacturing_form_view, name="manufacturing_new"),
    path("portal/bom/", manufacturing_workspace_view, {"forced_tab": "bom"}, name="manufacturing_bom"),
    path("portal/bom/new/", manufacturing_form_view, {"forced_mode": "bom"}, name="manufacturing_bom_new"),
    path("portal/job-out/", manufacturing_workspace_view, {"forced_tab": "job_out"}, name="manufacturing_job_out"),
    path("portal/job-out/new/", manufacturing_form_view, {"forced_mode": "job_out"}, name="manufacturing_job_out_new"),
    path("portal/job-in/", manufacturing_workspace_view, {"forced_tab": "job_in"}, name="manufacturing_job_in"),
    path("portal/job-in/new/", manufacturing_form_view, {"forced_mode": "job_in"}, name="manufacturing_job_in_new"),
    path("api/data/", manufacturing_api, name="manufacturing_api"),
]
