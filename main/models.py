from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
# from django.conf import settings
from cake.models import User
from django.utils.text import slugify
from main.distance import find_distance



class Category(models.Model):
    category_name = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=256, null=True, blank=True)
    image = models.ImageField(upload_to="category_images/", null=True, blank=True)
    slug = models.SlugField(max_length=255, null=True, blank=True)
    

    def __str__(self):
        return self.category_name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(
                self.category_name
            )  # Assuming 'name' is the field you want to use for the slug
        super().save(*args, **kwargs)


class Product(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="product_images/", null=True)
    description = models.TextField()
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    availability_status=models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)  # Field to track soft deletion


    @property
    def price_display(self):
        prices = self.productprice_set.values_list("price", flat=True)
        if prices:
            min_price = min(prices)
            max_price = max(prices)
            if max_price == min_price:
                return f"₹{max_price}"
            else:
                return f"₹{min_price} - ₹{max_price}"
        return "Not available"

    def save(self, *args, **kwargs):
        if not self.slug:
            # Automatically generate a slug from the name if not provided
            self.slug = slugify(self.name)
            
        # Check for uniqueness of name
        if Product.objects.exclude(pk=self.pk).filter(name=self.name).exists():
            raise ValidationError(f"A product with the name '{self.name}' already exists.")
        
        # Check for uniqueness of slug
        if Product.objects.exclude(pk=self.pk).filter(slug=self.slug).exists():
            raise ValidationError(f"A product with the slug '{self.slug}' already exists.")
        
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """Soft delete the product by setting the `deleted_at` field."""
        self.deleted_at = timezone.now()
        self.save()

    def restore(self, *args, **kwargs):
        """Restore a soft-deleted product."""
        self.deleted_at = None
        self.save()

    def __str__(self):
        return self.name


class ProductPrice(models.Model):
    product = models.ForeignKey("Product", on_delete=models.CASCADE)
    unit = models.CharField(max_length=10)
    price = models.DecimalField(decimal_places=2, max_digits=6)

    def __str__(self):
        return f"{self.unit} - ₹{self.price} "

    class Meta:
        ordering = ["price"]


class ProductImage(models.Model):
    product = models.ForeignKey("Product", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="product_images/", null=True)

    def __str__(self):
        return f"{self.product.name} - Image"


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255, blank=True, null=True)
    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=15)
    landmark = models.CharField(max_length=255, blank=True, null=True)
    pin_code = models.CharField(max_length=6)
    city = models.CharField(max_length=255)
    district = models.CharField(max_length=255, default="Ernakulam")
    shipping_charge = models.DecimalField(decimal_places=2, max_digits=6, default=0)

    def clean_pin_code(self):
        pin_code = self.pin_code

        # Check if the PIN code is six digits long and consists only of numbers
        if not (pin_code.isdigit() and len(pin_code) == 6):
            raise ValidationError("Please enter a valid 6-digit PIN code.")

    def __str__(self):
        return self.address_display

    @property
    def address_display(self):
        return f"{self.name}, \n{self.address_line_1} {self.address_line_2}, {self.landmark} \n {self.city}, {self.district} - {self.pin_code} \n Ph: {self.phone}"

    def delivery_distance(self):
        return find_distance(self.pin_code)

    def save(self, *args, **kwargs):
        self.shipping_charge = self.calculate_shipping_charge()
        super().save(*args, **kwargs)

    def calculate_shipping_charge(self):
        distance = self.delivery_distance()
        return calculate_shipping_charge(distance)
      

def calculate_shipping_charge(distance_km):
    # Define your shipping charge rules here
    base_charge = 100  # Base charge for the first 5 km
    charge_increase = 50  # Amount to increase the charge after every 5 km

    # Calculate the total shipping charge based on the distance
    if distance_km <= 5:
        total_charge = base_charge
    else:
        additional_distance = distance_km - 5
        charge_increases = additional_distance // 5  # Calculate how many 5 km increments there are
        total_charge = base_charge + charge_increases * charge_increase

    return total_charge

