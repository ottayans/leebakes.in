from datetime import datetime
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import TemplateView
from main.models import Product, Category, ProductPrice, ProductImage
from cart.models import Order
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import DetailView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .forms import ProductForm, ProductImageForm, ProductPriceForm,OrderStatusForm,ProductUpdateForm
from cake.models import Feedback
from cart.views import send_email_with_template
from django.contrib.auth import logout
from django.urls import reverse
from django.http import HttpResponseRedirect
from decimal import Decimal
from django.views.generic.edit import CreateView
from django.utils import timezone



STATUS_CHOICES = [
        "processing",
        "shipped",
        "delivered",
        "cancelled",
        "declined",
    ]
class DashboardIndexView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/index.html"

    def test_func(self):
        # Check if the user is a superadmin
        return self.request.user.is_superuser

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Add additional context data
        context["additional_data"] = "Some additional information"

        # Example: Query and add data from another model
        # Replace YourOtherModel with your actual model
        pending_status = [
            "pending",
            "placed",
            "processing",
            "shipped",
        ]
        today = datetime.now().date()
        context["pending_delivery"] = Order.objects.filter(
            delivery_date=today, cart__is_placed=True, order_status__in=pending_status
        )
        context["pending_orders_count"] = Order.objects.filter(
            cart__is_placed=True, order_status__in=pending_status
        ).count()

        return context


def orders_view(request):
    # Get filter parameters from the request
    status = request.GET.get("status", "")  # Filter by order status
    date = request.GET.get("date", "")  # Filter by date
    delivey_date = request.GET.get("delivey_date", "")  # Filter by date

    # Retrieve orders based on the provided filters
    orders = Order.objects.all().order_by('-id')
    title = "All Orders"

    if status:
        orders = orders.filter(order_status=status)
        title = f"{status} Orders"

    if date:
        # Assuming 'date' is a date field in your Order model
        orders = orders.filter(created_at=date)

    if delivey_date:
        # Assuming 'date' is a date field in your Order model
        orders = orders.filter(delivery_date=delivey_date)

    # Pagination
    page = request.GET.get("page", 1)
    paginator = Paginator(orders, 10)  # Show 10 orders per page
    try:
        order_list = paginator.page(page)
    except PageNotAnInteger:
        order_list = paginator.page(1)
    except EmptyPage:
        order_list = paginator.page(paginator.num_pages)

    return render(
        request, "dashboard/orders.html", {"order_list": order_list, "title": title}
    )


def orders_detail_view(request, pk):
    order = get_object_or_404(Order, pk=pk)
   
    return render(request, "dashboard/orders_detail.html", {"order": order, "status_choices":STATUS_CHOICES})


def orders_change_status_view(request, pk, status):
    order = get_object_or_404(Order, pk=pk)

    if status not in STATUS_CHOICES:
        print("error")
        messages.error(request, 'Invalid Choice.')
    else:
        order.order_status = status
        order.save()
        mail = send_email_with_template(
            f'Your Order is {order.order_status}',
            'cart/mail.html',
            {'order': order, "greetings": f'Hi { str(order.cart.user) }'},
            order.cart.user.username
        )
        print(mail)
    return redirect("dashboard:order_detail", pk=order.pk)

def product_delete_view(request, product_id):
    """Handle the soft deletion of a product."""
    product = get_object_or_404(Product, pk=product_id)
    product.deleted_at = timezone.now()
    product.save()
    return redirect('dashboard:products')


def products_view(request):
    # Get filter parameters from the request
    category = request.GET.get("category", "")  # Filter by category
    all_category_slugs = Category.objects.values_list("slug", flat=True)

    # Retrieve products that are not soft-deleted
    products = Product.objects.filter(deleted_at__isnull=True)

    if category:
        products = products.filter(category__slug=category)

    # Pagination
    page = request.GET.get("page", 1)
    paginator = Paginator(products, 10)  # Show 10 products per page
    try:
        products_list = paginator.page(page)
    except PageNotAnInteger:
        products_list = paginator.page(1)
    except EmptyPage:
        products_list = paginator.page(paginator.num_pages)

    return render(
        request,
        "dashboard/product/products.html",
        {"products_list": products_list, "category_options": list(all_category_slugs)},
    )



class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'dashboard/product/form.html'


    def form_invalid(self, form):
        # This method is called if the form is invalid
        return self.render_to_response(self.get_context_data(form=form))

    
    def form_valid(self, form):
        # Extract data from the form
        base_price = Decimal(form.cleaned_data.get('price', 0))  # Convert to Decimal
        unit = form.cleaned_data.get('unit')
        generate_price_variants = form.cleaned_data.get('generate_price_variants')

        # Save the product
        product = form.save()

        # Save the initial price
        ProductPrice.objects.create(product=product, price=base_price, unit=unit)

        unit_decimal = 1  # Assuming unit_decimal should be 1, ensure it's set correctly
        
        # Generate price variants if checkbox is checked
        if generate_price_variants:
            if unit_decimal > 0:  # Ensure unit is not zero or negative
                self.generate_price_variants(product, base_price, unit_decimal)

        return super().form_valid(form)

    def generate_price_variants(self, product, base_price, unit_decimal):
        # Define base price per kg as a Decimal
        base_price_per_kg = base_price / unit_decimal

        # Define weights for price variants in kg (as Decimal)
        weights = [Decimal('0.5'), Decimal('1.5'), Decimal('2'), Decimal('2.5'), Decimal('3')]  # weights in kg

        for weight in weights:
            if weight == Decimal('0.5'):
                # For 0.5 kg, price is half of 1 kg price + 100
                half_kg_price = (base_price_per_kg / 2) + Decimal('100')
                price_variant = half_kg_price
            elif weight == Decimal('1'):
                # For 1 kg, use the base price
                price_variant = base_price_per_kg
            else:
                # For weights above 1 kg, reduce 50 for each additional half kg
                extra_weight = weight - Decimal('1')
                reduction = (extra_weight / Decimal('0.5')) * Decimal('50')
                price_variant = base_price_per_kg * weight - reduction

            # Create ProductPrice entry
            ProductPrice.objects.create(product=product, price=price_variant, unit=f'{weight} kg')

    def get_success_url(self):
        return reverse_lazy("dashboard:product_details", kwargs={"slug": self.object.slug})

# View for displaying details of a product
class ProductDetailView(DetailView):
    model = Product
    template_name = "dashboard/product/detail.html"  # Replace with your template name
    context_object_name = "product"  # Name to access the product in the template

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Create forms for updating images and prices
        image_form = ProductImageForm()
        price_form = ProductPriceForm()

        # Add the forms to the context
        context["image_form"] = image_form
        context["price_form"] = price_form

        return context
class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "dashboard/product/product_form.html"

    def get_success_url(self):
        return reverse_lazy("dashboard:product_update", kwargs={"slug": self.get_object().slug})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['price_form'] = ProductPriceForm()
        context['image_form'] = ProductImageForm()
        context['prices'] = self.object.productprice_set.all()
        context['images'] = self.object.productimage_set.all()
        return context

    def form_invalid(self, form):
        return self.render_to_response(self.get_context_data(form=form))

    def post(self, request, *args, **kwargs):
        # Ensure the object is fetched correctly
        self.object = self.get_object()
        
        if 'create_price' in request.POST:
            return self.create_price(request)
        elif 'update_price' in request.POST:
            return self.update_price(request)
        elif 'delete_price' in request.POST:
            return self.delete_price(request)
        elif 'update_image' in request.POST:
            return self.update_image(request)
        elif 'delete_image' in request.POST:
            return self.delete_image(request)
        elif 'create_image' in request.POST:
            return self.create_image(request)
        elif 'update_product' in request.POST:
            return self.update_product(request)  # Handle product update
        
        return super().post(request, *args, **kwargs)

    def update_product(self, request):
        product = self.get_object()  # Get the product instance to update
        form = ProductUpdateForm(request.POST, request.FILES, instance=product)  # Pass instance to form

        if form.is_valid():
            new_name = form.cleaned_data.get('name')

            # Check if the name is changing and if the new name already exists in the database
            if new_name != product.name:
                if Product.objects.filter(name=new_name).exists():
                    form.add_error('name', 'A product with this name already exists.')
                    return self.form_invalid(form)

            # Update fields from the form
            product.name = new_name
            product.description = form.cleaned_data.get('description')

            # Handle image upload
            if 'image' in request.FILES:
                product.image = request.FILES['image']

            product.save()  # Save the updated product instance
            return redirect(self.get_success_url())
        else:
            return self.form_invalid(form)
  

    def create_image(self, request):
        form = ProductImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.product = self.get_object()  # Link the image to the current product
            image.save()
        else:
            context = self.get_context_data()
            context['image_form'] = form
            return self.render_to_response(context)
        
        return redirect(self.get_success_url())

    def create_price(self, request):
        form = ProductPriceForm(request.POST)
        if form.is_valid():
            price = form.save(commit=False)
            price.product = self.get_object()
            price.save()
        return redirect(self.get_success_url())

    def update_price(self, request):
        price_id = request.POST.get('price_id')
        unit = request.POST.get('unit')
        price = request.POST.get('price')

        product_price = ProductPrice.objects.get(id=price_id)
        product_price.unit = unit
        product_price.price = price
        product_price.save()
        return redirect(self.get_success_url())

    def delete_price(self, request):
        price_id = request.POST.get('price_id')
        product_price = ProductPrice.objects.get(id=price_id)
        product_price.delete()
        return redirect(self.get_success_url())

    def update_image(self, request):
        image_id = request.POST.get('image_id')
        product_image = ProductImage.objects.get(id=image_id)
        
        # Optionally handle image updating logic here
        return redirect(self.get_success_url())

    def delete_image(self, request):
        image_id = request.POST.get('image_id')
        product_image = ProductImage.objects.get(id=image_id)
        product_image.delete()
        return redirect(self.get_success_url())

    def calculate_price_for_weight(self, base_price, weight):
        from decimal import Decimal
        base_price = Decimal(base_price)
        weight = Decimal(weight)
        
        if weight <= 1:
            return base_price * weight + Decimal(100)
        else:
            additional_weight = weight - Decimal(1)
            return base_price + (base_price - Decimal(50)) * additional_weight

# View for deleting a product
class ProductDeleteView(DeleteView):
    model = Product
    template_name = "product_confirm_delete.html"  # Replace with your template name
    success_url = reverse_lazy("product_list")


def create_product_image(request, slug):
    product = get_object_or_404(Product, slug=slug)

    if request.method == "POST":
        form = ProductImageForm(request.POST, request.FILES)
        if form.is_valid():
            new_image = form.save(commit=False)
            new_image.product = product
            new_image.save()
            return redirect("dashboard:product_detail", slug=slug)
    else:
        form = ProductImageForm()

    return render(
        request,
        "dashboard/product/product_form.html",
        {"image_form": form, "price_form": ProductPriceForm(), "product": product},
    )


def create_product_price(request, slug):
    product = get_object_or_404(Product, slug=slug)

    if request.method == "POST":
        form = ProductPriceForm(request.POST)
        if form.is_valid():
            price = form.save(commit=False)
            price.product = product
            price.save()
            return redirect("dashboard:product_detail", slug=slug)
    else:
        form = ProductPriceForm()

    return render(
        request,
        "dashboard/product/product_form.html",
        {"price_form": form, "image_form": ProductImageForm(), "product": product},
    )


def delete_product_price(request, slug, pk):
    price = get_object_or_404(ProductPrice, pk=pk)
    price.delete()
    return redirect("dashboard:product_detail", slug=slug)


def delete_product_image(request, slug, pk):
    image = get_object_or_404(ProductImage, pk=pk)
    image.delete()
    return redirect("dashboard:product_detail", slug=slug)


def feedback_view(request):
    # Get filter parameters from the request

    # Retrieve orders based on the provided filters
    feedbacks = Feedback.objects.all()

    # Pagination
    page = request.GET.get("page", 1)
    paginator = Paginator(feedbacks, 10)  # Show 10 orders per page
    try:
        feedbacks = paginator.page(page)
    except PageNotAnInteger:
        feedbacks = paginator.page(1)
    except EmptyPage:
        feedbacks = paginator.page(paginator.num_pages)

    return render(
        request,
        "dashboard/feedbacks.html",
        {
            "feedbacks": feedbacks,
        },
    )


def change_availability_status(request,id):
    product=get_object_or_404(Product,pk=id)
    if request.method=='POST':
        new_status=request.POST.get('availability_status')=='True'
        product.availability_status=new_status
        product.save()
    return redirect('dashboard:products')    


def product_update_view(request, slug):
    product = get_object_or_404(Product, slug=slug)
    
    if request.method == 'POST':
        if 'update_price' in request.POST:
            price_id = request.POST.get('price_id')
            price_instance = get_object_or_404(ProductPrice, pk=price_id)
            form = ProductPriceForm(request.POST, instance=price_instance)
            if form.is_valid():
                form.save()
                return redirect('dashboard:product_update', slug=slug)  # Redirect to the same product detail page
            
        elif 'delete_price' in request.POST:
            price_id = request.POST.get('price_id')
            price_instance = get_object_or_404(ProductPrice, pk=price_id)
            price_instance.delete()
            return redirect('dashboard:product_update', slug=slug)  # Redirect to the same product detail page

    prices = product.productprice_set.all()
    price_form = ProductPriceForm()  # For adding new prices

    context = {
        'product': product,
        'prices': prices,
        'price_form': price_form
    }
    return render(request, 'dashboard/product/product_form.html', context)

def sign_out(request):
    logout(request)
    return redirect(reverse("cake:log_in"))    
