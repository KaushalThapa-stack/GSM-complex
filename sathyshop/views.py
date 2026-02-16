from django.shortcuts import render
from django.db.models import Count
from store.models import Product, Brand
from slider.models import SliderImage

def home(request):
    products = Product.objects.filter(is_available=True).order_by('-created_date')[:8]
    # Only include slider images with existing files to avoid blank slides
    valid_slider_images = []
    for si in SliderImage.objects.all():
        try:
            if si.image and si.image.name and si.image.storage.exists(si.image.name):
                valid_slider_images.append(si)
        except Exception:
            # Skip any entries that error while checking storage
            continue
    slider_images = valid_slider_images[:5]

    context = {
        'products' : products,
        'slider_images': slider_images,
    }

    return render (request, 'home.html',context)


def contact(request):
    return render(request, 'contact.html')


def about(request):
    return render(request, 'about.html')


def search_page(request):
    return render(request, 'search_page.html')

def FAQ(request):
    return render(request, 'FAQ.html')

def privacy_policy(request):
    return render(request, 'privacy_policy.html')

def terms_conditions(request):
    return render(request, 'terms_conditions.html')

def brand(request):
    brands = Brand.objects.annotate(product_count=Count('product'))
    context = {
        'brands': brands,
    }
    return render(request, 'brand.html', context)



def custom_404(request, exception=None):
    return render(request, '404.html', status=404)

