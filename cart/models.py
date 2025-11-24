from django.db import models
from main.models import Product, ProductPrice
from decimal import Decimal
from cake.models import User
import json
from main.models import Address
import uuid


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    session_key = models.CharField(max_length=255)
    is_placed = models.BooleanField(default=False)

    @classmethod
    def get_current_cart(cls, request):
        session_key = request.session.get("session_key")
        if not session_key:
            request.session.save()
            session_key = request.session.session_key

        if request.user.is_authenticated:
            try:
                cart = cls.objects.get(user=request.user, is_placed=False)
            except cls.DoesNotExist:
                try:
                    cart = cls.objects.get(session_key=session_key, is_placed=False)
                except cls.DoesNotExist:
                    cart, _ = cls.objects.get_or_create(
                        user=request.user, is_placed=False, session_key=session_key
                    )
                except cls.MultipleObjectsReturned:
                    cart = cls.objects.filter(session_key=session_key, is_placed=False).last()
                else:
                    cart.user = request.user
                    cart.save()
        
            except cls.MultipleObjectsReturned:
                cart = cls.objects.filter(session_key=session_key, is_placed=False).last()
        else:
            cart, _ = cls.objects.get_or_create(
                session_key=session_key, is_placed=False
            )
        return cart

    def add_item(self, product, price, quantity=1, eggless=False, message=None):
        try:
            existing_product = self.cartitem_set.get(product=product)
            existing_product.price = price.price
            existing_product.price_id = price
            existing_product.quantity = int(quantity)
            existing_product.eggless = eggless
            existing_product.message = message if message else existing_product.message
            existing_product.save()
        except CartItem.DoesNotExist:
            CartItem.objects.create(
                cart=self,
                product=product,
                product_name=product.name,
                price=price.price,
                price_id=price,
                quantity=quantity,
                eggless=eggless,
                message=message,
            )

    @property
    def cart_data(self):
        items_ls = []

        items = self.cartitem_set.all()

        for item in items:
            items_ls.append(
                {
                    "id": item.id,
                    "product_id": item.product.id,
                    "price_id": item.price_id.id,
                    "image": item.product.image.url,
                    "product_name": item.product_name,
                    "message": item.message,
                    "eggless": item.eggless,
                    "quantity": item.quantity,
                    "price": float(item.price),
                    "unit": item.price_id.unit if item.price_id else None,
                }
            )
        return json.dumps(items_ls)

    @property
    def total(self):
        cart_items = self.cartitem_set.all()
        return sum([item.total for item in cart_items])

    @property
    def subtotal(self):
        shipping = 0
        if self.order:
            shipping = (
                self.order.address_id.shipping_charge if self.order.address_id else 0
            )
        return self.total + shipping


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, blank=True, null=True
    )
    product_name = models.CharField(max_length=512, blank=True)
    quantity = models.IntegerField()
    eggless = models.BooleanField()
    message = models.TextField(null=True)
    price = models.DecimalField(decimal_places=2, max_digits=6, null=True, blank=True)

    price_id = models.ForeignKey(
        ProductPrice, blank=True, null=True, on_delete=models.SET_NULL
    )

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def total(self):
        base_price = self.price if self.price is not None else Decimal("0.00")

        # Check if the product is a cake and the eggless option is selected
        is_cake = self.product.category.category_name == "Cakes"
        is_eggless = self.eggless

        # Add an extra amount of 200 for cakes with the eggless option
        extra_amount = Decimal("200.00") if is_cake and is_eggless else Decimal("0.00")

        total_price = (base_price + extra_amount) * Decimal(str(self.quantity))

        return total_price


class Order(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    address = models.TextField()
    delivery_date = models.DateField(blank=True, null=True)
    payment_method = models.CharField(
        max_length=50,
        choices=[("cod", "Cash on Delivery"), ("online", "Online Payment")],
        null=True,
        blank=True,
    )
    address_id = models.ForeignKey(
        Address, blank=True, null=True, on_delete=models.SET_NULL
    )
    ORDER_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("payment-pending", "Payment Pending"),
        ("payment-faild", "Payment Faild"),
        ("placed", "Placed"),
        ("processing", "Processing"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
        ("declined", "Declined"),
    ]
    order_status = models.CharField(
        max_length=20, choices=ORDER_STATUS_CHOICES, default="pending"
    )
    cart = models.OneToOneField(
        "Cart", on_delete=models.SET_NULL, null=True, blank=True
    )

    def save(self, *args, **kwargs):
        if not self.order_status:
            self.order_status = "pending"

        super().save(*args, **kwargs)

    def get_ordered_items(self):
        return self.cart.cartitem_set.all()


class Transaction(models.Model):
    uid = models.UUIDField(default=uuid.uuid4, editable=False)
    order = models.ForeignKey(
        to=Order, on_delete=models.CASCADE, related_name="transaction_order"
    )
    is_success = models.BooleanField(default=False)
    session_id = models.TextField(blank=True, null=True)
    class Meta:
         constraints = [
            models.UniqueConstraint(
                fields=['order'],
                condition=models.Q(is_success=True),
                name='unique_successful_transaction'
            )
        ]