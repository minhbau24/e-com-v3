from django.contrib import admin
from django.urls import path
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    # Product endpoints
    path('api/products/', views.ProductListView.as_view(), name='product-list'),
    path('api/products/categories/', views.CategoryListView.as_view(), name='category-list'),
    path('api/products/top-selling/', views.TopSellingView.as_view(), name='top-selling'),
    path('api/products/flash-sale/', views.FlashSaleView.as_view(), name='flash-sale'),
    path('api/products/by-ids/', views.ProductsByIdsView.as_view(), name='products-by-ids'),
    path('api/products/<int:product_id>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('api/products/<int:product_id>/reviews/', views.ReviewListView.as_view(), name='product-reviews'),
]
