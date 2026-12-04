
from django.urls import path
from . import views

urlpatterns = [

    # Checkout Page
    path(
        'checkout/',
        views.checkout,
        name='checkout'
    ),

    # Order Success Page
    path(
        'success/<int:order_id>/',
        views.order_success,
        name='order_success'
    ),

    # My Orders Page
    path(
        'my-orders/',
        views.my_orders,
        name='my_orders'
    ),

]
