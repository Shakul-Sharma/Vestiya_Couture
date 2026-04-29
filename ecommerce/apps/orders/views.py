from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import Order, OrderItem
from .forms import CheckoutForm
from apps.cart.views import get_or_create_cart
from apps.cart.models import Cart, CartItem
from apps.users.models import Address


@login_required
def checkout_view(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('product', 'variant__size', 'variant__color').prefetch_related('product__images')

    if not items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('cart:detail')

    # Validate stock
    for item in items:
        if item.quantity > item.variant.stock:
            messages.error(request, f"Only {item.variant.stock} units of '{item.product.name}' available.")
            return redirect('cart:detail')

    if request.method == 'POST':
        form = CheckoutForm(user=request.user, data=request.POST)
        if form.is_valid():
            with transaction.atomic():
                saved_address = form.cleaned_data.get('address')
                if saved_address:
                    addr = saved_address
                    name = addr.full_name
                    phone = addr.phone
                    line1 = addr.address_line1
                    line2 = addr.address_line2
                    city = addr.city
                    state = addr.state
                    pincode = addr.pincode
                else:
                    name = form.cleaned_data['full_name']
                    phone = form.cleaned_data['phone']
                    line1 = form.cleaned_data['address_line1']
                    line2 = form.cleaned_data.get('address_line2', '')
                    city = form.cleaned_data['city']
                    state = form.cleaned_data['state']
                    pincode = form.cleaned_data['pincode']

                    if form.cleaned_data.get('save_address'):
                        Address.objects.create(
                            user=request.user, full_name=name, phone=phone,
                            address_line1=line1, address_line2=line2,
                            city=city, state=state, pincode=pincode
                        )

                subtotal = cart.get_total()
                shipping = cart.get_shipping_cost()

                order = Order.objects.create(
                    user=request.user,
                    shipping_name=name, shipping_phone=phone,
                    shipping_address_line1=line1, shipping_address_line2=line2,
                    shipping_city=city, shipping_state=state, shipping_pincode=pincode,
                    subtotal=subtotal,
                    shipping_cost=shipping,
                    total=subtotal + shipping,
                    payment_method=form.cleaned_data['payment_method'],
                )

                for item in items:
                    primary_img = item.product.get_primary_image()
                    img_url = primary_img.image.url if primary_img else ''
                    color_part = f" / {item.variant.color.name}" if item.variant.color else ""

                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        variant=item.variant,
                        product_name=item.product.name,
                        variant_info=f"{item.variant.size.name}{color_part}",
                        product_image=img_url,
                        price=item.product.price,
                        quantity=item.quantity,
                    )
                    # Deduct stock
                    item.variant.stock -= item.quantity
                    item.variant.save(update_fields=['stock'])
                    # Increment sold count
                    item.product.sold_count += item.quantity
                    item.product.save(update_fields=['sold_count'])

                # Mark COD orders as confirmed immediately
                if order.payment_method == 'cod':
                    order.status = 'confirmed'
                    order.payment_status = 'pending'
                    order.save(update_fields=['status', 'payment_status'])

                # Clear cart
                cart.items.all().delete()

                return redirect('orders:confirm', order_number=order.order_number)
    else:
        form = CheckoutForm(user=request.user)

    return render(request, 'orders/checkout.html', {
        'form': form,
        'cart': cart,
        'items': items,
    })


@login_required
def order_confirm_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_confirm.html', {'order': order})


@login_required
def order_list_view(request):
    orders = request.user.orders.prefetch_related('items').all()
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    items = order.items.all()
    steps = order.get_status_steps()
    return render(request, 'orders/order_detail.html', {'order': order, 'items': items, 'steps': steps})


@login_required
def cancel_order_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    if order.status in ('pending', 'confirmed'):
        # Restore stock
        for item in order.items.all():
            if item.variant:
                item.variant.stock += item.quantity
                item.variant.save(update_fields=['stock'])
        order.status = 'cancelled'
        order.save(update_fields=['status'])
        messages.success(request, f"Order #{order.order_number} has been cancelled.")
    else:
        messages.error(request, "This order cannot be cancelled.")
    return redirect('orders:detail', order_number=order_number)
