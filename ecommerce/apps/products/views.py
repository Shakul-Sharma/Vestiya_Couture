from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Product, Category, Review, ProductVariant
from .filters import ProductFilter
from apps.banners.services import get_active_banners


def home_view(request):
    featured = Product.objects.filter(is_featured=True, is_active=True).prefetch_related('images')[:8]
    new_arrivals = Product.objects.filter(is_active=True).prefetch_related('images')[:8]
    categories = Category.objects.filter(is_active=True).order_by('order')[:6]
    banners = get_active_banners()

    wishlist_ids = set()
    if request.user.is_authenticated:
        try:
            wishlist_ids = set(request.user.wishlist.products.values_list('id', flat=True))
        except Exception:
            pass

    return render(request, 'home.html', {
        'featured_products': featured,
        'new_arrivals': new_arrivals,
        'categories': categories,
        'banners': banners,
        'wishlist_ids': wishlist_ids,
    })


def product_list_view(request):
    queryset = Product.objects.filter(is_active=True).prefetch_related('images', 'variants')
    f = ProductFilter(request.GET, queryset=queryset)

    sort = request.GET.get('sort', '-created_at')
    sort_map = {
        'price_asc': 'price',
        'price_desc': '-price',
        'newest': '-created_at',
        'popular': '-sold_count',
        'rating': '-rating',
    }
    order_by = sort_map.get(sort, '-created_at')
    products = f.qs.order_by(order_by).distinct()

    paginator = Paginator(products, 20)
    page = paginator.get_page(request.GET.get('page'))

    wishlist_ids = set()
    if request.user.is_authenticated:
        try:
            wishlist_ids = set(request.user.wishlist.products.values_list('id', flat=True))
        except Exception:
            pass

    return render(request, 'products/product_list.html', {
        'filter': f,
        'page_obj': page,
        'sort': sort,
        'wishlist_ids': wishlist_ids,
        'total_count': products.count(),
    })


def product_detail_view(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    images = product.images.all()
    variants = product.variants.select_related('size', 'color').filter(stock__gt=0)
    reviews = product.reviews.select_related('user').all()[:10]
    related = Product.objects.filter(
        category=product.category, is_active=True
    ).exclude(pk=product.pk).prefetch_related('images')[:4]

    sizes = product.get_available_sizes()
    colors = product.get_available_colors()

    # Build size→color→stock mapping for JS
    variant_data = {}
    for v in product.variants.select_related('size', 'color'):
        size_name = v.size.name
        color_name = v.color.name if v.color else 'default'
        if size_name not in variant_data:
            variant_data[size_name] = {}
        variant_data[size_name][color_name] = {'stock': v.stock, 'id': v.pk}

    in_wishlist = False
    if request.user.is_authenticated:
        try:
            in_wishlist = product in request.user.wishlist.products.all()
        except Exception:
            pass

    return render(request, 'products/product_detail.html', {
        'product': product,
        'images': images,
        'variants': variants,
        'reviews': reviews,
        'related_products': related,
        'sizes': sizes,
        'colors': colors,
        'variant_data': variant_data,
        'in_wishlist': in_wishlist,
    })


@login_required
@require_POST
def add_review_view(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    rating = int(request.POST.get('rating', 5))
    title = request.POST.get('title', '')
    comment = request.POST.get('comment', '')

    if Review.objects.filter(product=product, user=request.user).exists():
        messages.warning(request, "You've already reviewed this product.")
    else:
        is_verified = product.orders_via_items.filter(
            order__user=request.user, order__status='delivered'
        ).exists() if hasattr(product, 'orders_via_items') else False

        Review.objects.create(
            product=product, user=request.user,
            rating=rating, title=title, comment=comment,
            is_verified_purchase=is_verified
        )
        # Update product rating
        from django.db.models import Avg
        agg = product.reviews.aggregate(avg=Avg('rating'))
        product.rating = round(agg['avg'] or 0, 1)
        product.review_count = product.reviews.count()
        product.save(update_fields=['rating', 'review_count'])
        messages.success(request, "Review submitted successfully!")

    return JsonResponse({'success': True})


def search_view(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.none()
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(category__name__icontains=query),
            is_active=True
        ).prefetch_related('images').distinct()

    paginator = Paginator(products, 20)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'products/search_results.html', {'page_obj': page, 'query': query})


def handler404(request, exception):
    return render(request, '404.html', status=404)


def handler500(request):
    return render(request, '500.html', status=500)
