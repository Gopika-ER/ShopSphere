
from django.urls import path
from . import views

urlpatterns = [

    # Homepage
    path('', views.home, name='home'),

    # Product Details
    path(
        'product/<int:product_id>/',
        views.product_detail,
        name='product_detail'
    ),

    # Admin - Manage Products
    path(
        'manage-products/',
        views.manage_products,
        name='manage_products'
    ),

    # Admin - Add Product
    path(
        'manage-products/add/',
        views.add_product,
        name='add_product'
    ),

    # Admin - Edit Product
    path(
        'manage-products/edit/<int:product_id>/',
        views.edit_product,
        name='edit_product'
    ),

    # Admin - Delete Product
    path(
        'manage-products/delete/<int:product_id>/',
        views.delete_product,
        name='delete_product'
    ),

]
