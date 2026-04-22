from rest_framework import serializers
from .models import Category, Seller, Product, ProductImage, Review, Customer


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['category_id', 'category_name', 'parent_id', 'url_key', 'level', 'product_count']

    def get_product_count(self, obj):
        return obj.products.count()


class SellerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seller
        fields = ['seller_id', 'seller_name']


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['image_id', 'base_url', 'large_url', 'medium_url', 'small_url', 'thumbnail_url']


class ReviewCustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['customer_id', 'full_name', 'avatar_url']


class ReviewSerializer(serializers.ModelSerializer):
    customer = ReviewCustomerSerializer(read_only=True)

    class Meta:
        model = Review
        fields = [
            'review_id', 'product_id', 'customer', 'rating',
            'title', 'content', 'status', 'thank_count',
            'comment_count', 'delivery_rating', 'created_at'
        ]


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for product listing."""
    thumbnail = serializers.SerializerMethodField()
    category_name = serializers.CharField(source='category.category_name', read_only=True, default=None)
    seller_name = serializers.CharField(source='seller.seller_name', read_only=True, default=None)

    class Meta:
        model = Product
        fields = [
            'product_id', 'product_name', 'price', 'rating_average',
            'review_count', 'quantity_sold', 'thumbnail',
            'category_name', 'seller_name', 'short_description'
        ]

    def get_thumbnail(self, obj):
        img = obj.images.first()
        if img:
            return (
                img.thumbnail_url or img.small_url or img.medium_url
                or img.large_url or img.base_url
            )
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    """Full product detail with images, seller, category."""
    images = ProductImageSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)
    seller = SellerSerializer(read_only=True)
    review_summary = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'product_id', 'product_name', 'short_description', 'description',
            'price', 'stock', 'rating_average', 'review_count', 'quantity_sold',
            'category', 'seller', 'images', 'review_summary',
            'created_at', 'updated_at'
        ]

    def get_review_summary(self, obj):
        reviews = obj.reviews.all()
        if not reviews.exists():
            return {'total': 0, 'breakdown': {}}
        breakdown = {}
        for i in range(1, 6):
            breakdown[str(i)] = reviews.filter(rating=i).count()
        return {
            'total': reviews.count(),
            'breakdown': breakdown
        }
