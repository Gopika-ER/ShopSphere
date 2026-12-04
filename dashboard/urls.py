
from django.urls import path
from . import views

urlpatterns = [

    # Admin Dashboard
    path(
        '',
        views.dashboard_home,
        name='dashboard_home'
    ),

    # Manage Orders
    path(
        'manage-orders/',
        views.manage_orders,
        name='manage_orders'
    ),

]
