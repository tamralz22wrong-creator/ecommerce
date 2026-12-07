from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from cart.models import Cart

from .forms import CheckoutForm
from .models import Order


def checkout(request):
    cart = Cart.for_request(request)
    if cart.is_empty():
        messages.error(request, 'السلة فارغة، أضف منتجاً أولاً.')
        return redirect('cart:detail')

    initial = {}
    if request.user.is_authenticated:
        initial['customer_name'] = request.user.get_full_name() or request.user.username

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                order = Order.create_from_cart(cart, form.cleaned_data, user=request.user)
            except ValueError as error:
                messages.error(request, str(error))
                return redirect('cart:detail')
            messages.success(request, f'تم إنشاء الطلب {order.reference}.')
            return redirect(order.get_absolute_url())
    else:
        form = CheckoutForm(initial=initial)

    return render(request, 'orders/checkout.html', {'cart': cart, 'form': form})


def detail(request, reference):
    order = get_object_or_404(Order.objects.prefetch_related('items'), reference=reference)
    return render(request, 'orders/detail.html', {'order': order})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'orders/list.html', {'orders': orders})
