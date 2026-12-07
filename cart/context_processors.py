def cart_summary(request):
    """Expose the cart item count to every template (header badge)."""
    if getattr(request, 'user', None) is None:
        return {'cart_count': 0}
    from .models import Cart

    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
    else:
        key = request.session.session_key if request.session else None
        cart = Cart.objects.filter(session_key=key).first() if key else None
    return {'cart_count': cart.count if cart else 0}


def site_meta(request):
    from django.conf import settings

    return {'site_name': getattr(settings, 'SITE_NAME', 'إياد ستور')}
