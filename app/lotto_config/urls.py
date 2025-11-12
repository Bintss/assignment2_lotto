# app/lotto_config/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # 인증
    path('users/', include('django.contrib.auth.urls')), 

    # 앱
    path('users/', include('users.urls')),

    # 페이지
    path('', include('lotto.urls')), 
]