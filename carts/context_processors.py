from .models import Cart,CartItem
from .views import _cart_id, _get_session_cart



def counter(request):
    cart_count = 0
    if 'admin' in request.path:
        return {}
    else:
        try:
            # Get cart from session (new system)
            cart = _get_session_cart(request)
            
            # Count total quantity from all items in session cart
            for key, item in cart.items():
                cart_count += item.get('quantity', 0)
        except Exception:
            cart_count = 0
    return dict(cart_count=cart_count)