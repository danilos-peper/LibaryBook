from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:sneaker_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<str:item_id>/', views.cart_remove, name='cart_remove'),
    path('order/create/', views.order_create, name='order_create'),
    path('order/payment/', views.order_payment, name='order_payment'),
    path('<slug:slug>/', views.product_detail, name='product_detail'),
]