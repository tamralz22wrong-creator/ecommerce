from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Category, Product

SORT_OPTIONS = {
    'newest': ('-created_at', 'الأحدث'),
    'price_asc': ('price', 'الأرخص أولاً'),
    'price_desc': ('-price', 'الأغلى أولاً'),
    'name': ('name', 'الاسم'),
}
DEFAULT_SORT = 'name'


def home(request):
    products = Product.objects.filter(is_active=True).select_related('category')

    query = (request.GET.get('q') or '').strip()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))

    category_slug = (request.GET.get('category') or '').strip()
    active_category = None
    if category_slug:
        active_category = Category.objects.filter(slug=category_slug).first()
        if active_category:
            products = products.filter(category=active_category)
        else:
            products = products.none()

    sort = request.GET.get('sort') or DEFAULT_SORT
    if sort not in SORT_OPTIONS:
        sort = DEFAULT_SORT
    products = products.order_by(SORT_OPTIONS[sort][0], 'pk')

    paginator = Paginator(products, 12)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'products/home.html', {
        'page': page,
        'products': page.object_list,
        'total': paginator.count,
        'categories': Category.objects.all(),
        'active_category': active_category,
        'query': query,
        'sort': sort,
        'sort_options': [(key, label) for key, (_, label) in SORT_OPTIONS.items()],
        'has_filters': bool(query or category_slug),
    })


def detail(request, pk):
    product = get_object_or_404(
        Product.objects.select_related('category'), pk=pk, is_active=True
    )
    related = (
        Product.objects.filter(is_active=True, category=product.category)
        .exclude(pk=product.pk)[:4]
        if product.category
        else Product.objects.none()
    )
    return render(request, 'products/detail.html', {
        'product': product,
        'related': related,
    })
