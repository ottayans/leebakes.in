from django import forms
from main.models import *
from cart.models import *

class AddToCartForm(forms.Form):
    product_id = forms.IntegerField(widget=forms.HiddenInput)
    quantity = forms.FloatField(initial=1)
    eggless = forms.BooleanField(required=False, initial=False)
    delivery_date = forms.DateField()
    message = forms.CharField(widget=forms.Textarea, required=False)
    price = forms.DecimalField(
        widget=forms.HiddenInput, required=False
    )  # Hidden input for the price
    price_id = forms.IntegerField()

    def clean_quantity(self):
        quantity = self.cleaned_data["quantity"]
        if quantity <= 0:
            raise forms.ValidationError("Quantity must be greater than zero.")
        return quantity


class PaymentForm(forms.Form):
    name_on_card = forms.CharField(
        max_length=255,
        widget=forms.TextInput(
            attrs={"class": "cart-in", "placeholder": "Name on card"}
        ),
    )
    card_number = forms.CharField(
        max_length=16,
        widget=forms.TextInput(
            attrs={"class": "cart-in", "placeholder": "1111 2222 3333 4444"}
        ),
    )
    expiration_date = forms.CharField(
        max_length=5,
        widget=forms.TextInput(attrs={"class": "cart-in2", "placeholder": "mm/yy"}),
    )
    cvv = forms.CharField(
        max_length=3,
        widget=forms.TextInput(attrs={"class": "cart-in2", "placeholder": "123"}),
    )
class OrderForm(forms.ModelForm):
    # Add a field to choose an existing address or add a new one
    address_choice = forms.ModelChoiceField(
        queryset=None,
        required=False,
        widget=forms.RadioSelect,
        empty_label="Add a new address",
    )

    class Meta:
        model = Order
        fields = ['address_choice', 'payment_method', 'order_status', 'cart']

    def __init__(self, user, *args, **kwargs):
        super(OrderForm, self).__init__(*args, **kwargs)

        # Set the queryset for the address_choice field based on the user
        self.fields['address_choice'].queryset = Address.objects.filter(user=user)

    def clean(self):
        cleaned_data = super().clean()

        # Validate that either an existing address or a new one is selected
        address_choice = cleaned_data.get('address_choice')
        address = cleaned_data.get('address')

        if not address_choice and not address:
            raise forms.ValidationError("Please select an existing address or add a new one.")

        return cleaned_data
    

class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ['address_line_1', 'address_line_2', 'phone', 'landmark', 'pin_code', 'city', 'district']    