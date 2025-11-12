# app/lotto/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('mypage/', views.mypage_view, name='mypage'),
]