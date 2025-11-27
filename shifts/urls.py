# shifts/urls.py

from django.urls import path
from . import views

app_name = 'shifts'

urlpatterns = [
    # シフトカレンダー表示（デフォルト）
    path('', views.shift_calendar_view, name='calendar'),
    # シフト登録
    path('add/', views.add_shift, name='add_shift'),
    # シフト修正機能（shift_idをURLから取得）
    path('modify/<int:shift_id>/', views.modify_shift, name='modify_shift'),
    # シフト削除機能（shift_idをURLから取得）
    path('delete/<int:shift_id>/', views.delete_shift, name='delete_shift'),
]