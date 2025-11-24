from django.contrib import admin
from .models import Category, Product, ProductImage, ProductPrice, Address

# Register your models here.
admin.site.register(Address)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0  # Number of empty extra forms to display


class ProductPriceInline(admin.TabularInline):
    model = ProductPrice
    extra = 0  # Number of empty extra forms to display


class ProductAdmin(admin.ModelAdmin):
    readonly_fields = ("slug",)
    inlines = [ProductPriceInline, ProductImageInline]


admin.site.register(Product, ProductAdmin)


class ProductInline(admin.TabularInline):
    model = Product
    extra = 0  # Number of empty extra forms to display
    readonly_fields = ("slug",)


class CategoryAdmin(admin.ModelAdmin):
    inlines = [
        ProductInline,
    ]
    readonly_fields = ("slug",)


admin.site.register(Category, CategoryAdmin)
