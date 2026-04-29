from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Cart, CartItem
from apps.products.models import Product, ProductVariant


def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        # Merge session cart if it exists
        if created:
            session_key = request.session.session_key
            if session_key:
                session_cart = Cart.objects.filter(session_key=session_key).first()
                if session_cart:
                    for item in session_cart.items.all():
                        existing = CartItem.objects.filter(cart=cart, variant=item.variant).first()
                        if existing:
                            existing.quantity += item.quantity
                            existing.save()
                        else:
                            item.cart = cart
                            item.save()
                    session_cart.delete()
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart, _ = Cart.objects.get_or_create(session_key=session_key, user=None)
    return cart


def cart_detail_view(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('product', 'variant__size', 'variant__color').prefetch_related('product__images')
    return render(request, 'cart/cart.html', {'cart': cart, 'items': items})


@require_POST
def add_to_cart_view(request):
    variant_id = request.POST.get('variant_id')
    quantity = int(request.POST.get('quantity', 1))

    variant = get_object_or_404(ProductVariant, pk=variant_id)

    if not variant.is_in_stock:
        return JsonResponse({'success': False, 'message': 'Out of stock'}, status=400)

    if quantity > variant.stock:
        quantity = variant.stock

    cart = get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(
        cart=cart, variant=variant,
        defaults={'product': variant.product, 'quantity': 0}
    )
    item.quantity = min(item.quantity + quantity, variant.stock)
    item.save()

    return JsonResponse({
        'success': True,
        'message': f"'{variant.product.name}' added to cart!",
        'cart_count': cart.get_item_count(),
        'cart_total': str(cart.get_total()),
    })


@require_POST
def update_cart_view(request):
    item_id = request.POST.get('item_id')
    quantity = int(request.POST.get('quantity', 1))

    cart = get_or_create_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)

    if quantity <= 0:
        item.delete()
    else:
        item.quantity = min(quantity, item.variant.stock)
        item.save()

    return JsonResponse({
        'success': True,
        'cart_count': cart.get_item_count(),
        'cart_total': str(cart.get_total()),
        'item_total': str(item.get_total()) if quantity > 0 else '0',
        'shipping_cost': str(cart.get_shipping_cost()),
        'grand_total': str(cart.get_grand_total()),
    })


@require_POST
def remove_from_cart_view(request):
    item_id = request.POST.get('item_id')
    cart = get_or_create_cart(request)
    CartItem.objects.filter(pk=item_id, cart=cart).delete()
    return JsonResponse({
        'success': True,
        'cart_count': cart.get_item_count(),
        'cart_total': str(cart.get_total()),
        'grand_total': str(cart.get_grand_total()),
    })
