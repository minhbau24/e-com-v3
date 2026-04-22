from rest_framework import generics, filters, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q, Avg
from .models import Product, Category, Review, ProductImage
from .serializers import (
    ProductListSerializer, ProductDetailSerializer,
    CategorySerializer, ReviewSerializer
)


class ProductListView(generics.ListAPIView):
    """
    GET /api/products/
    Query params: category, search, sort, min_price, max_price
    """
    serializer_class = ProductListSerializer

    def get_queryset(self):
        qs = Product.objects.select_related('category', 'seller').prefetch_related('images').all()

        # Filter by category
        category_id = self.request.query_params.get('category')
        if category_id:
            qs = qs.filter(category_id=category_id)

        # Search
        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(
                Q(product_name__icontains=search) |
                Q(short_description__icontains=search)
            )

        # Price range
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        if min_price:
            qs = qs.filter(price__gte=min_price)
        if max_price:
            qs = qs.filter(price__lte=max_price)

        # Sorting
        sort = self.request.query_params.get('sort', '-quantity_sold')
        valid_sorts = {
            'price_asc': 'price',
            'price_desc': '-price',
            'newest': '-created_at',
            'best_seller': '-quantity_sold',
            'rating': '-rating_average',
        }
        sort_field = valid_sorts.get(sort, sort)
        qs = qs.order_by(sort_field)

        return qs


class ProductDetailView(generics.RetrieveAPIView):
    """
    GET /api/products/<product_id>/
    """
    serializer_class = ProductDetailSerializer
    queryset = Product.objects.select_related('category', 'seller').prefetch_related('images', 'reviews__customer').all()
    lookup_field = 'product_id'


class CategoryListView(generics.ListAPIView):
    """
    GET /api/products/categories/
    """
    serializer_class = CategorySerializer
    queryset = Category.objects.all()
    pagination_class = None


class ReviewListView(generics.ListAPIView):
    """
    GET /api/products/<product_id>/reviews/
    """
    serializer_class = ReviewSerializer

    def get_queryset(self):
        product_id = self.kwargs['product_id']
        qs = Review.objects.select_related('customer').filter(product_id=product_id)

        # Filter by rating
        rating = self.request.query_params.get('rating')
        if rating:
            qs = qs.filter(rating=rating)

        return qs.order_by('-created_at')


class TopSellingView(generics.ListAPIView):
    """
    GET /api/products/top-selling/
    Top selling products for homepage.
    """
    serializer_class = ProductListSerializer
    pagination_class = None

    def get_queryset(self):
        limit = int(self.request.query_params.get('limit', 20))
        return Product.objects.select_related('category', 'seller') \
            .prefetch_related('images') \
            .order_by('-quantity_sold')[:limit]


class FlashSaleView(generics.ListAPIView):
    """
    GET /api/products/flash-sale/
    Products with high ratings and good prices — simulated flash sale.
    """
    serializer_class = ProductListSerializer
    pagination_class = None

    def get_queryset(self):
        limit = int(self.request.query_params.get('limit', 10))
        return Product.objects.select_related('category', 'seller') \
            .prefetch_related('images') \
            .filter(rating_average__gte=4.0, price__gt=0) \
            .order_by('price')[:limit]


class ProductsByIdsView(APIView):
    """
    POST /api/products/by-ids/
    Body: {"ids": [1, 2, 3]}
    Used by recommender-service and frontend to fetch product details by IDs.
    """
    def post(self, request):
        ids = request.data.get('ids', [])
        if not ids:
            return Response([], status=status.HTTP_200_OK)

        products = Product.objects.select_related('category', 'seller') \
            .prefetch_related('images') \
            .filter(product_id__in=ids)

        serializer = ProductListSerializer(products, many=True)
        return Response(serializer.data)
