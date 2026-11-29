from apps.marketing_leads.carts.selectors.portal_selectors import CartPortalSelector
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from apps.marketing_leads.carts.models import CartProfile, CartItem
from apps.marketing_leads.carts.serializers.cart_serializer import CartProfileSerializer, CartItemSerializer

class CartViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartProfileSerializer

    def get_queryset(self):
        # ஒவ்வொரு பயனருக்கும் பிரத்யேகமான கார்ட்டை வழங்க அல்லது உருவாக்க
        return CartPortalSelector.get_cart_qs_for_user(self.request.user)

    def list(self, request, *args, **kwargs):
        cart = CartPortalSelector.get_or_create_cart(request.user)
        serializer = self.get_serializer(cart)
        return Response(serializer.data)


class CartItemViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartItemSerializer

    def get_queryset(self):
        return CartPortalSelector.get_cart_items_for_user(self.request.user)

    def perform_create(self, serializer):
        cart = CartPortalSelector.get_or_create_cart(self.request.user)
        serializer.save(cart=cart)