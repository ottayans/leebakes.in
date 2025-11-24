from django import forms
from main.models import Product, ProductImage, ProductPrice
from cart.models import Order
from django.core.exceptions import ValidationError
from django.utils.text import slugify


class ProductUpdateForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'image']
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-control"}),
            "image": forms.FileInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        name = cleaned_data.get("name")
        slug = cleaned_data.get("slug")

        # Check if name already exists
        if Product.objects.exclude(pk=self.instance.pk).filter(name=name).exists():
            self.add_error('name', f"A product with the name '{name}' already exists.")

        # Check if slug already exists
        if Product.objects.exclude(pk=self.instance.pk).filter(slug=slug).exists():
            self.add_error('slug', f"A product with the slug '{slug}' already exists.")
        
        return cleaned_data

class ProductForm(forms.ModelForm):
    price = forms.DecimalField(decimal_places=2, max_digits=10)
    unit = forms.CharField(max_length=10)
    generate_price_variants = forms.BooleanField(required=False, label="Do you want to create price variants?")
    price_per_kg = forms.DecimalField(decimal_places=2, max_digits=10, widget=forms.HiddenInput(), required=False)

    class Meta:
        model = Product
        fields = ["name", "category", "image", "description", "price", "unit", "generate_price_variants"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-control"}),
            "image": forms.FileInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control"}),
            "price": forms.NumberInput(attrs={"class": "form-control"}),
            "unit": forms.TextInput(attrs={"class": "form-control"}),
            "generate_price_variants": forms.CheckboxInput(attrs={"class": "form-check-input"})
        }

    def clean(self):
        cleaned_data = super().clean()
        name = cleaned_data.get("name")
        slug = cleaned_data.get("slug")

        # Check if name already exists
        if Product.objects.exclude(pk=self.instance.pk).filter(name=name).exists():
            self.add_error('name', f"A product with the name '{name}' already exists.")

        # Check if slug already exists
        if Product.objects.exclude(pk=self.instance.pk).filter(slug=slug).exists():
            self.add_error('slug', f"A product with the slug '{slug}' already exists.")
        
        return cleaned_data

class ProductImageForm(forms.ModelForm):
    class Meta(object):
        model = ProductImage
        fields = [
            "image",
        ]

    widgets = {
        "image": forms.FileInput(attrs={"class": "form-control"}),
    }


class ProductPriceForm(forms.ModelForm):
    class Meta(object):
        model = ProductPrice
        fields = ["price", "unit"]
        widgets = {
            "price": forms.NumberInput(attrs={"class": "form-control"}),
            "unit": forms.TextInput(attrs={"class": "form-control"}),
        }


class OrderStatusForm(forms.ModelForm):
    status = forms.ChoiceField(choices=Order.ORDER_STATUS_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))

    
    class Meta:
        model = Order
        fields = ["status"]