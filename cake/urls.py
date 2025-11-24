
from django.urls import path
from . import views

app_name='cake'

urlpatterns = [
  
    path('signup/',views.signup,name="signup"),
    path('log_in/',views.log_in, name='log_in'),
    path('contact/',views.contact, name='contact'),
    path('userprofile/',views.userprofile, name='userprofile'),
    path('signout/',views.signout, name='signout'),
    path('customer-support/',views.customer_support, name='customer_support'),
    path('terms-and-conditions/',views.terms, name='terms'),
    path('privacy-policy/',views.privacy, name='privacy'),
    path('refund-and-cancellation/',views.refund, name='refund'),
]
