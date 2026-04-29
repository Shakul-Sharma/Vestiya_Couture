from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from .forms import RegisterForm, LoginForm, ProfileForm, AddressForm
from .models import Address, Wishlist
from apps.products.models import Product


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.first_name or user.email}! Account created successfully.")
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    next_url = request.GET.get('next', '/')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.email}!")
            return redirect(next_url)
        else:
            messages.error(request, "Invalid email or password.")
    else:
        form = LoginForm()
    return render(request, 'users/login.html', {'form': form, 'next': next_url})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You've been logged out.")
    return redirect('home')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('users:profile')
    else:
        form = ProfileForm(instance=request.user)
    addresses = request.user.addresses.all()
    orders = request.user.orders.all()[:5]
    return render(request, 'users/profile.html', {'form': form, 'addresses': addresses, 'orders': orders})


@login_required
def add_address_view(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, "Address added successfully.")
            next_url = request.GET.get('next', 'users:profile')
            return redirect(next_url)
    else:
        form = AddressForm()
    return render(request, 'users/address_form.html', {'form': form, 'action': 'Add'})


@login_required
def edit_address_view(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            messages.success(request, "Address updated.")
            return redirect('users:profile')
    else:
        form = AddressForm(instance=address)
    return render(request, 'users/address_form.html', {'form': form, 'action': 'Edit'})


@login_required
@require_POST
def delete_address_view(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    address.delete()
    messages.success(request, "Address deleted.")
    return redirect('users:profile')


@login_required
@require_POST
def toggle_wishlist_view(request, product_id):
    import json
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    if product in wishlist.products.all():
        wishlist.products.remove(product)
        in_wishlist = False
        msg = "Removed from wishlist"
    else:
        wishlist.products.add(product)
        in_wishlist = True
        msg = "Added to wishlist"
    from django.http import JsonResponse
    return JsonResponse({'in_wishlist': in_wishlist, 'message': msg})


@login_required
def wishlist_view(request):
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    products = wishlist.products.filter(is_active=True).prefetch_related('images')
    return render(request, 'users/wishlist.html', {'products': products})
