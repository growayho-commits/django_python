from apps.marketing_leads.wishlists.models.wishlist_profile import Wishlist


class WishlistPortalSelector:
    @staticmethod
    def get_user_wishlists(user):
        return Wishlist.objects.filter(user=user)
