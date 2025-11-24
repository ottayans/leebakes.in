from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.DashboardIndexView.as_view(), name="index"),
    path("feedbacks/", views.feedback_view, name="feedbacks"),
    path("orders/", views.orders_view, name="orders"),
    path("orders/<int:pk>/", views.orders_detail_view, name="order_detail"),
    path("orders/<int:pk>/change/<str:status>/", views.orders_change_status_view, name="change_order_status"),
    path('sign_out/',views.sign_out, name='sign_out'),

    #products
    path("product/", views.products_view, name="products"),
    path("product/create/", views.ProductCreateView.as_view(), name="product_create"),
    path("product/<slug:slug>/detail/", views.ProductDetailView.as_view(), name="product_details"),
    path("product/<slug:slug>/update/", views.ProductUpdateView.as_view(), name="product_update"),
    path("product/<slug:slug>/delete/", views.ProductDeleteView.as_view(), name="product_delete"),
    path("product/<slug:slug>/image/", views.create_product_image, name="product_image"),
    path("product/<slug:slug>/image/<int:pk>/delete/", views.delete_product_image, name="product_image_delete"),
    path('products/delete/<int:product_id>/', views.product_delete_view, name='product_delete'),

    path("product/<slug:slug>/price/", views.create_product_price, name="product_price"),
    path("product/<slug:slug>/price/<int:pk>/delete/", views.delete_product_price, name="product_price_delete"),

    path("product/change-status/<int:id>/",views.change_availability_status,name='change_availability'),
    path('products/<slug:slug>/',views.product_update_view, name='product_detail'),

    

    
]
