from rest_framework import serializers
from .models import CartSession, BuyHistory


class CartSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartSession
        fields = [
            'cart_session_id', 'customer_id', 'product_id',
            'quantity', 'added_at', 'removed_at', 'purchased_at'
        ]
        read_only_fields = ['cart_session_id', 'added_at']


class CartAddSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(default=1, min_value=1)


class BuyHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BuyHistory
        fields = [
            'purchase_id', 'order_id', 'customer_id', 'product_id',
            'seller_id', 'quantity', 'price_at_purchase', 'total_price',
            'purchased_at', 'delivery_date', 'review_id', 'created_at'
        ]


class CheckoutSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
