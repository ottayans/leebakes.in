from django.urls import path
from . import views

app_name = "api"

urlpatterns = [
    path("v1/add-to-cart/", views.AddToCartView.as_view(), name="add_to_cart"),
    path("v1/cart/item/<int:pk>/", views.DeleteCartItem.as_view(), name="delete_cart_item"),
    path("v1/address/", views.AddressCreateView.as_view(), name="address"),
    path("v1/address/<int:pk>/", views.AddressDeleteView.as_view(), name="address_delete"),
    path("v1/delivery/check/", views.DistanceCheckAPIView.as_view(), name="delivery_check"),
]
