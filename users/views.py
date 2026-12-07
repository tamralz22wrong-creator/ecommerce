from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from orders.models import Order

from .forms import LoginForm, RegisterForm


def register(request):
    if request.user.is_authenticated:
        return redirect('products:home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f'أهلاً {user.username}، تم إنشاء الحساب.')
            return redirect('products:home')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('products:home')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            messages.success(request, 'تم تسجيل الدخول.')
            next_url = request.POST.get('next') or request.GET.get('next')
            return redirect(next_url or 'products:home')
    else:
        form = LoginForm(request)
    return render(request, 'users/login.html', {'form': form, 'next': request.GET.get('next', '')})


@require_POST
def logout_view(request):
    auth_logout(request)
    messages.success(request, 'تم تسجيل الخروج.')
    return redirect('products:home')


@login_required
def profile(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'users/profile.html', {'orders': orders})
