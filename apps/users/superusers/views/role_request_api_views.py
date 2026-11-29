from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions

import json
from apps.users.superusers.models import RoleUpgradeRequest
from apps.users.superusers.models.role_upgrade_request import SUB_ROLE_OPTIONS
from apps.users.superusers.forms.role_forms import RoleUpgradeRequestForm
from apps.users.superusers.serializers.role_request_serializer import RoleUpgradeRequestSerializer
from apps.users.superusers.services.role_request_service import (
    RoleUpgradeRequestService,
    get_user_current_role,
)
from apps.users.superusers.views.superuser_views import get_user_dashboard_url


@login_required

class UserRoleUpgradeRequestAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user_requests = SuperuserPortalSelector.get_user_role_requests(request.user)
        serializer = RoleUpgradeRequestSerializer(user_requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = RoleUpgradeRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user, status="pending")
            return Response(
                {"message": "Role request submitted successfully.", "data": serializer.data},
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class SuperuserRoleUpgradeRequestManageView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        status_filter = request.GET.get("status", "pending")
        requests_qs = SuperuserPortalSelector.get_all_role_requests(status_filter)
        serializer = RoleUpgradeRequestSerializer(requests_qs, many=True)
        return Response(serializer.data)

    def post(self, request, pk):
        action = request.data.get("action")
        remarks = request.data.get("admin_remarks", "")
        try:
            updated_req = RoleUpgradeRequestService.update_status_and_notify(pk, action, remarks)
            return Response(
                {"message": f"Successfully {action}ed request.", "status": updated_req.status},
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
