# accounts/urls.py

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    # 認証関連
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),

    # ログアウト処理 (POSTのみを受け付け、処理専用)
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # ログアウト確認ページ (GETでアクセスし、確認画面を表示する)
    path('logout_confirm/', views.logout_confirm, name='logout_confirm'),

    # サインアップと問い合わせ
    # UserCreationFormを使った新規ユーザー登録
    path('signup/', views.signup, name='signup'),
    # お問い合わせフォームの表示と送信処理
    path('contact/', views.contact_view, name='contact'),
    # お問い合わせ完了ページの表示
    path('contact/done/', views.contact_done_view, name='contact_done'),
]