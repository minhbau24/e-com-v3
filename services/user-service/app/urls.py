from django.contrib import admin
from django.urls import path
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/users/', views.CustomerListView.as_view(), name='customer-list'),
    path('api/users/login/', views.LoginView.as_view(), name='login'),
    path('api/users/interactions/', views.InteractionCreateView.as_view(), name='interaction-create'),
    path('api/users/<int:customer_id>/', views.ProfileView.as_view(), name='profile'),
    path('api/users/<int:customer_id>/interactions/', views.InteractionLogView.as_view(), name='interaction-log'),
]
