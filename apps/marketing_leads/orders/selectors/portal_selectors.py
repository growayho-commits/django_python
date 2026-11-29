from django.shortcuts import get_object_or_404
from apps.marketing_leads.orders.models.order_profile import OrderItem, OrderProfile


class OrderPortalSelector:
    @staticmethod
    def get_my_orders(user):
        return OrderProfile.objects.filter(user=user).prefetch_related("items__catalogue").order_by("-created_at")

    @staticmethod
    def get_incoming_orders(user, can_manage_all: bool):
        if can_manage_all:
            return OrderProfile.objects.prefetch_related("items__catalogue").order_by("-created_at")
        return OrderProfile.objects.filter(items__catalogue__owner=user).prefetch_related("items__catalogue").distinct().order_by("-created_at")

    @staticmethod
    def get_order_detail(pk):
        return get_object_or_404(OrderProfile.objects.prefetch_related("items__catalogue"), pk=pk)

    @staticmethod
    def get_orders_for_user(user):
        return OrderProfile.objects.all() if user.is_superuser else OrderProfile.objects.filter(user=user)

    @staticmethod
    def get_order_items_for_user(user):
        return OrderItem.objects.all() if user.is_superuser else OrderItem.objects.filter(order__user=user)
