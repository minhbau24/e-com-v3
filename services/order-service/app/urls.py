from django.contrib import admin
from django.urls import path
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/orders/cart/', views.CartView.as_view(), name='cart'),
    path('api/orders/cart/<int:cart_session_id>/', views.CartDeleteView.as_view(), name='cart-delete'),
    path('api/orders/cart/<int:cart_session_id>/update/', views.CartUpdateView.as_view(), name='cart-update'),
    path('api/orders/checkout/', views.CheckoutView.as_view(), name='checkout'),
    path('api/orders/history/', views.OrderHistoryView.as_view(), name='order-history'),
]
