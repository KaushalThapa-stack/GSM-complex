from django.urls import path
from carts import views

app_name = 'carts'
  

urlpatterns = [
    path('', views.cart, name='cart'),
    path('add_cart/<int:product_id>/', views.add_cart, name='add_cart'),
    path('update/<str:item_key>/', views.update_item, name='update_item'),
    path('decrement/<str:item_key>/', views.decrement_item, name='decrement_item'),
    path('remove/<str:item_key>/', views.remove_item, name='remove_item'),
    path('checkout/', views.checkout, name='checkout'),
]