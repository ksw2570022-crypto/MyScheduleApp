# MyScheduleApp/urls.py

from django.contrib import admin
from django.urls import path, include
# ルートURL(/)にアクセスがあった際、他のURLへリダイレクトするためのモジュール
from django.views.generic.base import RedirectView

urlpatterns = [
    # プロジェクトのルートURL('/')にアクセスした場合、'shifts/'へ一時的にリダイレクトする
    path('', RedirectView.as_view(url='shifts/', permanent=False), name='home'),

    path('admin/', admin.site.urls), # Django管理サイト

    # /accounts/で始まるURLは、accounts/urls.pyにルーティングを委譲
    path('accounts/', include('accounts.urls')),
    # /shifts/で始まるURLは、shifts/urls.pyにルーティングを委譲
    path('shifts/', include('shifts.urls')),
    # /payments/で始まるURLは、payments/urls.pyにルーティングを委譲
    path('payments/', include('payments.urls')),
]