from django.shortcuts import render, get_object_or_404
from .models import Product, Category
from cart.models import Cart
from django.db.models import Count


def index(request):
    products = Product.objects.filter(deleted_at__isnull=True)[0:4]
    categories = Category.objects.all().order_by("id")[0:4]
    return render(
        request, "reg/index.html", {"products": products, "categories": categories}
    )


def single(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related_products = Product.objects.filter(category=product.category,deleted_at__isnull=True).exclude(
        id=product.id
    )[:4]
    cart = Cart.get_current_cart(request)
    is_product_in_cart = (
        cart.cartitem_set.filter(product=product).exists()
    )
    if is_product_in_cart:
        in_cart_item = Cart.get_current_cart(request).cartitem_set.get(product=product)
    else:
        in_cart_item = {
            "eggless": False,
            "quantity": 1,
            "message": "",
            "price_id_id": product.productprice_set.first().id,
        }
    return render(
        request,
        "reg/single-product.html",
        {
            "product": product,
            "related_products": related_products,
            "is_in_cart": is_product_in_cart,
            "in_cart_item": in_cart_item,
        },
    )


def product(request, category_id=None):
    categories = Category.objects.annotate(num_products=Count("product")).filter(
        num_products__gt=0
    )
    selected_category = None
    products = Product.objects.filter(deleted_at__isnull=True)

    if category_id:
        selected_category = get_object_or_404(Category, id=category_id)
        products = products.filter(category=selected_category)

    # Get related ProductPrice objects for the products
    product_prices = []
    for product in products:
        product_prices.extend(product.productprice_set.all())

    return render(
        request,
        "reg/product.html",
        {
            "categories": categories,
            "products": products,
            "selected_category": selected_category,
            "product_prices": product_prices,
        },
    )
