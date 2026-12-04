
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from products.models import Product
from .models import Cart, CartItem


# Add Product to Cart
@login_required(login_url='login')
def add_to_cart(request, product_id):

    if request.method == 'POST':

        product = get_object_or_404(Product, id=product_id)

        if product.stock <= 0:
            messages.error(request, 'This product is out of stock.')
            return redirect('product_detail', product_id=product.id)

        cart, created = Cart.objects.get_or_create(user=request.user)

        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': 1}
        )

        if not item_created:
            if cart_item.quantity < product.stock:
                cart_item.quantity += 1
                cart_item.save()
            else:
                messages.error(
                    request,
                    'Sorry! Maximum available stock reached.'
                )
                return redirect('product_detail', product_id=product.id)

        messages.success(
            request,
            f'{product.name} added to your cart successfully!'
        )

        return redirect('cart_detail')

    return redirect('home')


# Display Cart
@login_required(login_url='login')
def cart_detail(request):

    cart = Cart.objects.filter(user=request.user).first()

    cart_items = []

    if cart:
        cart_items = cart.items.select_related('product').all()

    return render(request, 'cart/cart_detail.html', {
        'cart': cart,
        'cart_items': cart_items,
    })


# Increase Quantity
@login_required(login_url='login')
def increase_quantity(request, item_id):

    if request.method == 'POST':

        cart_item = get_object_or_404(
            CartItem,
            id=item_id,
            cart__user=request.user
        )

        if cart_item.quantity < cart_item.product.stock:
            cart_item.quantity += 1
            cart_item.save()

            messages.success(
                request,
                'Quantity increased successfully!'
            )
        else:
            messages.error(
                request,
                'Maximum available stock reached!'
            )

    return redirect('cart_detail')


# Decrease Quantity
@login_required(login_url='login')
def decrease_quantity(request, item_id):

    if request.method == 'POST':

        cart_item = get_object_or_404(
            CartItem,
            id=item_id,
            cart__user=request.user
        )

        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()

            messages.success(
                request,
                'Quantity decreased successfully!'
            )
        else:
            messages.error(
                request,
                'Minimum quantity is 1. Remove the product instead.'
            )

    return redirect('cart_detail')


# Remove Product from Cart
@login_required(login_url='login')
def remove_from_cart(request, item_id):

    if request.method == 'POST':

        cart_item = get_object_or_404(
            CartItem,
            id=item_id,
            cart__user=request.user
        )

        product_name = cart_item.product.name

        cart_item.delete()

        messages.success(
            request,
            f'{product_name} removed from your cart successfully!'
        )

    return redirect('cart_detail')
