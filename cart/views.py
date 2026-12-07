from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from products.models import Product

from .models import Cart


def detail(request):
    cart = Cart.for_request(request)
    return render(request, 'cart/detail.html', {'cart': cart})


@require_POST
def add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if not product.in_stock:
        messages.error(request, f'{product.name} غير متوفر حالياً.')
        return redirect(product.get_absolute_url())

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, min(quantity, product.stock))

    cart = Cart.for_request(request)
    cart.add(product, quantity)
    messages.success(request, f'تمت إضافة {product.name} إلى السلة.')

    if request.POST.get('buy_now'):
        return redirect('orders:checkout')
    return redirect('cart:detail')


@require_POST
def update(request, item_id):
    cart = Cart.for_request(request)
    item = get_object_or_404(cart.items.select_related('product'), pk=item_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1

    if quantity <= 0:
        item.delete()
        messages.success(request, 'تم حذف المنتج من السلة.')
    else:
        item.quantity = min(quantity, max(item.product.stock, 1))
        item.save(update_fields=['quantity'])
        messages.success(request, 'تم تحديث الكمية.')
    return redirect('cart:detail')


@require_POST
def remove(request, item_id):
    cart = Cart.for_request(request)
    item = get_object_or_404(cart.items, pk=item_id)
    item.delete()
    messages.success(request, 'تم حذف المنتج من السلة.')
    return redirect('cart:detail')
