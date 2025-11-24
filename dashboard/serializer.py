# serializers.py
from rest_framework import serializers
from .models import ProductPrice

class ProductPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductPrice
        fields = ['id', 'unit', 'price']
