
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction

from cart.models import Cart
from products.models import Product
from .models import Order, OrderItem
from .forms import CheckoutForm


# Checkout
@login_required(login_url='login')
def checkout(request):

    cart = Cart.objects.filter(user=request.user).first()

    if not cart or not cart.items.exists():
        messages.error(request, 'Your cart is empty!')
        return redirect('cart_detail')

    cart_items = cart.items.select_related('product').all()

    if request.method == 'POST':

        form = CheckoutForm(request.POST)

        if form.is_valid():

            try:
                with transaction.atomic():

                    # Recheck stock
                    locked_items = []

                    for item in cart_items:
                        product = Product.objects.select_for_update().get(
                            id=item.product_id
                        )

                        if item.quantity > product.stock:
                            raise ValueError(
                                f'Insufficient stock for {product.name}.'
                            )

                        locked_items.append((item, product))

                    # Calculate total price
                    total_amount = sum(
                        product.price * item.quantity
                        for item, product in locked_items
                    )

                    # Create Order
                    order = form.save(commit=False)
                    order.user = request.user
                    order.total_amount = total_amount
                    order.save()

                    # Create Order Items and reduce stock
                    for item, product in locked_items:

                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            quantity=item.quantity,
                            price=product.price
                        )

                        product.stock -= item.quantity
                        product.save(update_fields=['stock'])

                    # Clear Cart
                    cart.items.all().delete()

                messages.success(
                    request,
                    'Your order has been placed successfully!'
                )

                return redirect('order_success', order_id=order.id)

            except (ValueError, Product.DoesNotExist) as error:

                messages.error(request, str(error))
                return redirect('cart_detail')

    else:
        form = CheckoutForm()

    context = {
        'form': form,
        'cart_items': cart_items,
        'total_price': cart.total_price(),
    }

    return render(request, 'orders/checkout.html', context)


# Order Success
@login_required(login_url='login')
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        'orders/order_success.html',
        {'order': order}
    )


# My Orders
@login_required(login_url='login')
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    context = {
        'orders': orders
    }

    return render(
        request,
        'orders/my_orders.html',
        context
    )
