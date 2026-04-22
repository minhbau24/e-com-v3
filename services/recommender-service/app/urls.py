from django.contrib import admin
from django.urls import path
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/recommend/', views.RecommendView.as_view(), name='recommend'),
    path('api/recommend/health/', views.HealthView.as_view(), name='health'),
    path('api/recommend/similar/<int:product_id>/', views.SimilarProductsView.as_view(), name='similar'),
    path('api/recommend/chat/', views.ChatView.as_view(), name='chat'),
]
