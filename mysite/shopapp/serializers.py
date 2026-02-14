from rest_framework import serializers

from .models import Product, Order


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("pk",
                  "name",
                  "price",
                  "discount",
                  "created_at",
                  "description",
                  "archived",
                  "preview",
                  )


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ("pk",
                  "delivery_address",
                  "promocode",
                  "created_at",
                  "receipt",
                  "user",
                  "products",
                  )
