
from django.shortcuts import get_object_or_404, render, redirect
from django.conf import settings
from django.http import JsonResponse

from category.models import Category, ChildCategory, ParentCategory
from .models import Product, ReviewRating, Brand
from carts.models import CartItem
from carts.views import _cart_id
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q, Avg
from .form import ReviewForm
from django.contrib import messages
from orders.models import OrderProduct


def store(request, parent_slug=None, child_slug=None, slug=None):
    """
    Store view supporting parent and child category filtering with brand filtering.
    Filter rules:
    - User can filter by CHILD CATEGORY OR BRAND, not both
    - Selecting child category resets brand
    - Selecting brand resets child category
    """
    products = Product.objects.filter(is_available=True)
    parent_category = None
    child_category = None
    brand = None
    child_categories_list = []
    brands_list = []
    sort_by = 'latest'
    
    # Get all available brands
    brands_list = Brand.objects.all().order_by('name')
    
    # Get brand from request
    brand_id = request.GET.get('brand')
    child_slug_param = request.GET.get('child_category')
    
    # Handle legacy category slug
    if slug:
        try:
            category = Category.objects.get(slug=slug)
            products = products.filter(category=category)
        except Category.DoesNotExist:
            pass
    
    if parent_slug:
        try:
            parent_category = ParentCategory.objects.get(slug=parent_slug)
            # Filter products by parent category
            products = products.filter(child_category__parent=parent_category)
            # Get all child categories under this parent
            child_categories_list = parent_category.children.all()
            
            # Handle child category filter
            if child_slug_param:
                try:
                    child_category = ChildCategory.objects.get(slug=child_slug_param, parent=parent_category)
                    # Further filter by child category
                    products = products.filter(child_category=child_category)
                    # Reset brand when child category is selected
                    brand_id = None
                except ChildCategory.DoesNotExist:
                    pass
            
            # Handle brand filter (only if child category is not selected)
            if not child_slug_param and brand_id:
                try:
                    brand = Brand.objects.get(id=brand_id)
                    # Filter by specific brand only
                    products = products.filter(brand=brand)
                except Brand.DoesNotExist:
                    brand = None
            
            # If child_slug URL param exists (from navigation), use it
            if child_slug and not child_slug_param:
                try:
                    child_category = ChildCategory.objects.get(slug=child_slug, parent=parent_category)
                    products = products.filter(child_category=child_category)
                    brand_id = None
                except ChildCategory.DoesNotExist:
                    pass
        
        except ParentCategory.DoesNotExist:
            pass
    else:
        # No parent slug - apply brand filter if available
        if brand_id and not child_slug_param:
            try:
                brand = Brand.objects.get(id=brand_id)
                # Filter by specific brand only
                products = products.filter(brand=brand)
            except Brand.DoesNotExist:
                brand = None
    
    # Handle sorting
    sort_by = request.GET.get('sort_by', 'latest')
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    else:  # latest
        products = products.order_by('-created_date')
    
    # Pagination - 8 products per page
    paginator = Paginator(products, 8)
    page = request.GET.get('page')
    paged_products = paginator.get_page(page)
    product_count = products.count()
    
    context = {
        'products': paged_products,
        'product_count': product_count,
        'parent_category': parent_category,
        'child_category': child_category,
        'child_categories': child_categories_list,
        'brands': brands_list,
        'selected_brand': brand,
        'parent_slug': parent_slug,
        'sort_by': sort_by,
    }
    
    return render(request, 'store/store.html', context)


def product_detail(request, parent_slug, product_slug):
    """Product detail view with combo size support"""
    try:
        parent_category = ParentCategory.objects.get(slug=parent_slug)
        single_product = Product.objects.get(
            child_category__parent=parent_category,
            slug=product_slug
        )
        in_cart = CartItem.objects.filter(
            cart__cart_id=_cart_id(request),
            product=single_product
        ).exists()
    except (ParentCategory.DoesNotExist, Product.DoesNotExist):
        raise

    # Check if product is in user's orders
    orderproduct = None
    if request.user.is_authenticated:
        try:
            orderproduct = OrderProduct.objects.filter(
                user=request.user,
                product_id=single_product.id
            ).exists()
        except OrderProduct.DoesNotExist:
            orderproduct = None
    
    # Get reviews
    reviews = ReviewRating.objects.filter(product_id=single_product.id, status=True)
    
    # Get random products for "You may also like"
    import random
    all_products = list(Product.objects.filter(is_available=True).exclude(id=single_product.id))
    random_products = random.sample(all_products, min(len(all_products), 5))
    
    context = {
        'single_product': single_product,
        'in_cart': in_cart,
        'orderproduct': orderproduct,
        'reviews': reviews,
        'random_products': random_products,
        'OWNER_PHONE': getattr(settings, 'OWNER_PHONE', '9779848421050'),
    }
    
    return render(request, 'store/product_detail.html', context)


def search(request):
    """Search products by name, description, child category, and brand"""
    products = Product.objects.none()  # Start with empty queryset
    product_count = 0
    keyword = ''
    brand = None
    brands_list = Brand.objects.all().order_by('name')
    sort_by = 'latest'
    
    # Only search if keyword is provided
    if 'keyword' in request.GET:
        keyword = request.GET['keyword'].strip()
        if keyword:
            # Filter available products by keyword
            products = Product.objects.filter(
                is_available=True
            ).filter(
                Q(discription__icontains=keyword) |
                Q(product_name__icontains=keyword) |
                Q(child_category__name__icontains=keyword) |
                Q(brand__name__icontains=keyword)
            )
            product_count = products.count()
    
    # Handle brand filter
    brand_id = request.GET.get('brand')
    if brand_id:
        try:
            brand = Brand.objects.get(id=brand_id)
            products = products.filter(brand=brand)
            product_count = products.count()
        except Brand.DoesNotExist:
            brand = None
    
    # Handle sorting
    sort_by = request.GET.get('sort_by', 'latest')
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    else:  # latest
        products = products.order_by('-created_date')
    
    # Pagination - 8 products per page
    paginator = Paginator(products, 8)
    page = request.GET.get('page')
    paged_products = paginator.get_page(page)
    
    # Create product_ratings dictionary
    product_ratings = {}
    for product in paged_products:
        reviews = ReviewRating.objects.filter(product=product, status=True)
        if reviews.exists():
            avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
            review_count = reviews.count()
            product_ratings[product.id] = {
                'avg_rating': avg_rating,
                'review_count': review_count
            }
    
    context = {
        'products': paged_products,
        'product_count': product_count,
        'product_ratings': product_ratings,
        'keyword': keyword,
        'brands': brands_list,
        'selected_brand': brand,
        'sort_by': sort_by,
    }
    return render(request, 'store/store.html', context)


def submit_review(request, product_id):
    """Submit or update a product review"""
    url = request.META.get('HTTP_REFERER')
    if request.method == 'POST':
        try:
            reviews = ReviewRating.objects.get(user__id=request.user.id, product__id=product_id)
            form = ReviewForm(request.POST, instance=reviews)
            form.save()
            messages.success(request, 'Thank you! Your review has been updated.')
            return redirect(url)
        except ReviewRating.DoesNotExist:
            form = ReviewForm(request.POST)
            if form.is_valid():
                data = ReviewRating()
                data.subject = form.cleaned_data['subject']
                data.review = form.cleaned_data['review']
                data.rating = form.cleaned_data['rating']
                data.ip = request.META.get('REMOTE_ADDR')
                data.product_id = product_id
                data.user_id = request.user.id
                data.save()
                messages.success(request, 'Thank you! Your review has been submitted.')
                return redirect(url)


