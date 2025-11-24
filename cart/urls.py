from django.urls import path
from . import views

app_name = "cart"

urlpatterns = [
    path("cart/", views.cart, name="cart"),
    path("check-out/", views.chekout_view, name="checkout"),
    path(
        "cart/remove/<int:cart_item_id>/",
        views.remove_from_cart,
        name="remove_from_cart",
    ),
    path(
        "cart/update/<int:cart_item_id>/",
        views.update_cart_item,
        name="update_cart_item",
    ),

    path(
        "palce-order",
        views.place_order_view,
        name="place_order",
    ),
    path(
        "orders",
        views.orders_view,
        name="orders",
    ),
    path(
        "orders/<int:pk>/payment/",
        views.payemnt_view,
        name="payment",
    ),
    path(
        "orders/payment/success/<uuid>/",
        views.payment_success,
        name="payment_success",
    ),
    path(
        "orders/payment/fail/<uuid>/",
        views.payment_cancelled,
        name="payment_cancelled",
    ),
    path(
        "payments/", views.webhook_for_payment, name="payments"
    ),
    path(
        "test/", views.mail_test, name="mail_test"
    )
]
