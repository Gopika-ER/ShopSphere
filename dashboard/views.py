
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum

from products.models import Product
from accounts.models import Profile
from orders.models import Order


# Admin Dashboard
@login_required(login_url='login')
@staff_member_required(login_url='login')
def dashboard_home(request):

    total_products = Product.objects.count()
    total_customers = Profile.objects.count()
    total_orders = Order.objects.count()

    total_revenue = Order.objects.exclude(
        status='Cancelled'
    ).aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    recent_orders = Order.objects.select_related(
        'user'
    ).order_by('-created_at')[:5]

    context = {
        'total_products': total_products,
        'total_customers': total_customers,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'pending_orders': Order.objects.filter(status='Pending').count(),
        'processing_orders': Order.objects.filter(status='Processing').count(),
        'shipped_orders': Order.objects.filter(status='Shipped').count(),
        'delivered_orders': Order.objects.filter(status='Delivered').count(),
        'cancelled_orders': Order.objects.filter(status='Cancelled').count(),
    }

    return render(request, 'dashboard/dashboard.html', context)


# Manage Orders
@login_required(login_url='login')
@staff_member_required(login_url='login')
def manage_orders(request):

    if request.method == 'POST':

        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')

        valid_statuses = dict(Order.STATUS_CHOICES)

        order = get_object_or_404(Order, id=order_id)

        if new_status in valid_statuses:

            order.status = new_status
            order.save(update_fields=['status'])

            messages.success(
                request,
                f'Order #{order.id} status updated successfully!'
            )

        else:
            messages.error(request, 'Invalid order status.')

        return redirect('manage_orders')

    orders = Order.objects.select_related(
        'user'
    ).prefetch_related(
        'items__product'
    ).order_by('-created_at')

    context = {
        'orders': orders,
        'status_choices': Order.STATUS_CHOICES,
    }

    return render(
        request,
        'dashboard/manage_orders.html',
        context
    )
