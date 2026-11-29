from apps.marketing_leads.wishlists.models.wishlist_profile import Wishlist as WishlistProfile

class WishlistSelector:
    @staticmethod
    def get_user_wishlist(user_id: str):
        return WishlistProfile.objects.filter(user_id=user_id)
