

from django.urls import path
from . import views

urlpatterns = [

    # Add Product to Cart
    path(
        'add/<int:product_id>/',
        views.add_to_cart,
        name='add_to_cart'
    ),

    # Display Cart
    path(
        '',
        views.cart_detail,
        name='cart_detail'
    ),

    # Increase Quantity
    path(
        'increase/<int:item_id>/',
        views.increase_quantity,
        name='increase_quantity'
    ),

    # Decrease Quantity
    path(
        'decrease/<int:item_id>/',
        views.decrease_quantity,
        name='decrease_quantity'
    ),

    # Remove Product from Cart
    path(
        'remove/<int:item_id>/',
        views.remove_from_cart,
        name='remove_from_cart'
    ),

]
