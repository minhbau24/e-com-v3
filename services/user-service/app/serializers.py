from rest_framework import serializers
from .models import Customer, UserInteraction


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            'customer_id', 'full_name', 'avatar_url',
            'joined_time', 'total_reviews', 'total_thanks', 'group_id'
        ]


class CustomerLoginSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()

    def validate_customer_id(self, value):
        try:
            Customer.objects.get(customer_id=value)
        except Customer.DoesNotExist:
            raise serializers.ValidationError("Không tìm thấy khách hàng với ID này.")
        return value


class UserInteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserInteraction
        fields = [
            'interaction_id', 'customer_id', 'product_id',
            'action_type', 'rating', 'quantity', 'session_id', 'timestamp'
        ]
        read_only_fields = ['interaction_id', 'timestamp']


class UserInteractionCreateSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    product_id = serializers.IntegerField()
    action_type = serializers.ChoiceField(choices=[
        'impression', 'click', 'view_detail',
        'add_to_wishlist', 'add_to_cart', 'remove_from_cart',
        'purchase', 'review'
    ])
    rating = serializers.IntegerField(required=False, allow_null=True)
    quantity = serializers.IntegerField(default=1)
    session_id = serializers.CharField(required=False, allow_null=True, allow_blank=True)
