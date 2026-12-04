
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST

from .models import Product, Category


# Homepage
def home(request):

    products = Product.objects.select_related('category').all()

    search_query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '').strip()
    sort_by = request.GET.get('sort', '')

    if search_query:
        products = products.filter(name__icontains=search_query)

    if selected_category:
        products = products.filter(category__slug=selected_category)

    if sort_by == 'price_low':
        products = products.order_by('price')

    elif sort_by == 'price_high':
        products = products.order_by('-price')

    elif sort_by == 'newest':
        products = products.order_by('-created_at')

    else:
        products = products.order_by('id')

    categories = Category.objects.all()

    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': selected_category,
        'sort_by': sort_by,
    }

    return render(request, 'products/home.html', context)


# Product Details
def product_detail(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    return render(
        request,
        'products/product_detail.html',
        {'product': product}
    )


# Admin - Manage Products
@login_required(login_url='login')
@staff_member_required(login_url='login')
def manage_products(request):

    products = Product.objects.select_related(
        'category'
    ).order_by('-id')

    return render(
        request,
        'products/manage_products.html',
        {'products': products}
    )


# Admin - Add Product
@login_required(login_url='login')
@staff_member_required(login_url='login')
def add_product(request):

    categories = Category.objects.all()

    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        price = request.POST.get('price', '').strip()
        stock = request.POST.get('stock', '').strip()
        category_id = request.POST.get('category', '')

        try:
            price_value = float(price)
            stock_value = int(stock)

            if not name or not description:
                raise ValueError

            if price_value <= 0 or stock_value < 0:
                raise ValueError

            product = Product(
                name=name,
                description=description,
                price=price_value,
                stock=stock_value,
            )

            if category_id:
                product.category = get_object_or_404(
                    Category,
                    id=category_id
                )

            if request.FILES.get('image'):
                product.image = request.FILES['image']

            product.save()

            messages.success(request, 'Product added successfully!')

            return redirect('manage_products')

        except (ValueError, TypeError):
            messages.error(
                request,
                'Please enter valid product details.'
            )

    return render(
        request,
        'products/product_form.html',
        {
            'categories': categories,
            'page_title': 'Add Product',
            'product': None,
        }
    )


# Admin - Edit Product
@login_required(login_url='login')
@staff_member_required(login_url='login')
def edit_product(request, product_id):

    product = get_object_or_404(Product, id=product_id)
    categories = Category.objects.all()

    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        price = request.POST.get('price', '').strip()
        stock = request.POST.get('stock', '').strip()
        category_id = request.POST.get('category', '')

        try:
            price_value = float(price)
            stock_value = int(stock)

            if not name or not description:
                raise ValueError

            if price_value <= 0 or stock_value < 0:
                raise ValueError

            product.name = name
            product.description = description
            product.price = price_value
            product.stock = stock_value

            if category_id:
                product.category = get_object_or_404(
                    Category,
                    id=category_id
                )
            else:
                product.category = None

            if request.FILES.get('image'):
                product.image = request.FILES['image']

            product.save()

            messages.success(request, 'Product updated successfully!')

            return redirect('manage_products')

        except (ValueError, TypeError):
            messages.error(
                request,
                'Please enter valid product details.'
            )

    return render(
        request,
        'products/product_form.html',
        {
            'categories': categories,
            'page_title': 'Edit Product',
            'product': product,
        }
    )


# Admin - Delete Product
@login_required(login_url='login')
@staff_member_required(login_url='login')
@require_POST
def delete_product(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    product_name = product.name

    product.delete()

    messages.success(
        request,
        f'{product_name} deleted successfully!'
    )

    return redirect('manage_products')
