from django.contrib import admin
from cart.models import Cart, CartItem, Order, Transaction
# Register your models here.

admin.site.register(Order)
admin.site.register(Transaction)


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0  # Number of empty extra forms to display
    readonly_fields = ('total',)  # Add a readonly field for displaying total


class CartAdmin(admin.ModelAdmin):
    inlines = [
        CartItemInline,
    ]


admin.site.register(Cart, CartAdmin)
