# payments/urls.py

from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    # 支払いカレンダー表示（デフォルト）
    path('', views.payment_calendar_view, name='calendar'),
    # 支払い登録
    path('add/', views.add_payment, name='add_payment'),
    # 支払い修正機能（payment_idをURLから取得）
    path('modify/<int:payment_id>/', views.modify_payment, name='modify_payment'),
    # 支払い削除機能（payment_idをURLから取得）
    path('delete/<int:payment_id>/', views.delete_payment, name='delete_payment'),
]