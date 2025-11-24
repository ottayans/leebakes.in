from rest_framework import serializers
from cart.models import Order
from main.models import Address


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ("id", "order_status")


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        exclude = ("user",)


class PINCodeSerializer(serializers.Serializer):
    pin_code = serializers.CharField(max_length=10, min_length=6, required=True)
