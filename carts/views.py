from django.shortcuts import render, redirect, get_object_or_404
from urllib.parse import quote as urlquote
from django.conf import settings
from store.models import Product
import uuid


def _get_session_cart(request):
    return request.session.get('cart', {})


def _save_session_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart


def _find_matching_item(cart, product_id, variation, sizes):
    for key, item in cart.items():
        if item.get('product_id') == product_id and item.get('variation') == variation and item.get('size') == sizes:
            return key
    return None


def add_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    try:
        quantity = int(request.POST.get('quantity', 1))
        if quantity < 1:
            quantity = 1
    except:
        quantity = 1

    variation = request.POST.get('color', '').strip()

    sizes = {}
    for size_key in ['upper_size', 'lower_size', 'shoe_size']:
        val = request.POST.get(size_key, '').strip()
        if val:
            sizes[size_key] = val

    cart = _get_session_cart(request)
    existing_key = _find_matching_item(cart, product.id, variation, sizes)
    if existing_key:
        item = cart[existing_key]
        item['quantity'] = min(item.get('quantity', 0) + quantity, max(0, product.stock))
        cart[existing_key] = item
    else:
        key = str(uuid.uuid4())
        cart[key] = {
            'product_id': product.id,
            'name': product.product_name,
            'image': product.get_image_url(),
            'url': product.get_url() if callable(getattr(product, 'get_url', None)) else '',
            'size': sizes,
            'variation': variation,
            'quantity': min(quantity, max(0, product.stock)),
            'price': float(product.price),
        }

    _save_session_cart(request, cart)
    return redirect('carts:cart')


def update_item(request, item_key):
    cart = _get_session_cart(request)
    if item_key in cart:
        try:
            qty = int(request.GET.get('qty', cart[item_key].get('quantity', 1)))
        except:
            qty = cart[item_key].get('quantity', 1)
        if qty <= 0:
            cart.pop(item_key)
        else:
            product = get_object_or_404(Product, id=cart[item_key]['product_id'])
            cart[item_key]['quantity'] = min(qty, max(0, product.stock))
        _save_session_cart(request, cart)
    return redirect('carts:cart')


def decrement_item(request, item_key):
    cart = _get_session_cart(request)
    if item_key in cart:
        if cart[item_key]['quantity'] > 1:
            cart[item_key]['quantity'] -= 1
        else:
            cart.pop(item_key)
        _save_session_cart(request, cart)
    return redirect('carts:cart')


def remove_item(request, item_key):
    cart = _get_session_cart(request)
    if item_key in cart:
        cart.pop(item_key)
        _save_session_cart(request, cart)
    return redirect('carts:cart')


def cart(request):
    cart = _get_session_cart(request)
    cart_items = []
    total = 0
    quantity = 0
    for key, it in cart.items():
        subtotal = float(it.get('price', 0)) * int(it.get('quantity', 0))
        cart_items.append({
            'key': key,
            'product_id': it.get('product_id'),
            'name': it.get('name'),
            'image': it.get('image'),
            'url': it.get('url'),
            'size': it.get('size'),
            'variation': it.get('variation'),
            'quantity': int(it.get('quantity', 0)),
            'price': float(it.get('price', 0)),
            'sub_total': subtotal,
        })
        total += subtotal
        quantity += int(it.get('quantity', 0))

    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
    }
    # build WhatsApp place-order URL
    if cart_items:
        lines = []
        lines.append('')
        lines.append('\U0001F9FE ORDER FROM WEBSITE')
        lines.append('')
        lines.append(' Auto-generated order')
        lines.append(' Please do not edit the details above')
        lines.append('')
        for it in cart_items:
            size_text = ''
            if isinstance(it['size'], dict):
                parts = []
                for k, v in it['size'].items():
                    parts.append(f"{k}: {v}")
                size_text = '; '.join(parts)
            else:
                size_text = str(it['size'])
            lines.append(f"- {it['name']}\n  Size: {size_text}\n  Variation: {it['variation']}\n  Quantity: {it['quantity']}\n  Price: {it['price']}")
        lines.append('')
        lines.append(f"GRAND TOTAL: {total}")
        msg = '\n'.join(lines)
        owner = getattr(settings, 'OWNER_PHONE', '9779848421050')
        wa_url = f"https://wa.me/{owner}?text={urlquote(msg)}"
        context['place_order_whatsapp'] = wa_url
    else:
        context['place_order_whatsapp'] = ''
    return render(request, 'store/cart.html', context)


def checkout(request):
    return redirect('carts:cart')
