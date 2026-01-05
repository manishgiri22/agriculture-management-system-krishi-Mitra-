"""Context processors for e-commerce app."""
from .models import Cart


def cart_count(request):
    """Add cart item count to context for all templates."""
    if request.user.is_authenticated and hasattr(request.user, 'is_buyer') and request.user.is_buyer():
        cart_count = Cart.objects.filter(buyer=request.user).count()
        return {'cart_count': cart_count}
    return {'cart_count': 0}

