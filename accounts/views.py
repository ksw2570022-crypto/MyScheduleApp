# accounts/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import views as auth_views

# メール送信に必要なモジュールとフォームをインポート
from django.core.mail import send_mail, mail_admins
from django.template.loader import render_to_string # テンプレートからメール本文を生成
from django.conf import settings # settings.pyからメール設定などを取得
from .forms import ContactForm
import datetime # 問い合わせ日時取得のため

# --- サインアップビュー ---
def signup(request):
    if request.method == 'POST':
        # POSTデータでフォームを初期化
        form = UserCreationForm(request.POST)
        if form.is_valid():
            # フォームが有効ならユーザーを保存
            user = form.save()
            # サインアップ後、ログインページなどにリダイレクト
            return redirect('accounts:login')
    else:
        # GETリクエストの場合、空のフォームを表示
        form = UserCreationForm()
    return render(request, 'accounts/signup.html', {'form': form})

# --- ログアウト確認ビュー ---
def logout_confirm(request):
    # ログアウト確認ページを表示
    return render(request, 'accounts/logout.html', {'view_title': 'ログアウト確認'})

# --- お問い合わせビュー ---
def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            # フォームデータを取得
            user_email = form.cleaned_data['email']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']

            # ログインユーザー情報を取得 (ログインユーザーからの問い合わせの場合)
            # ログインしていなければ"ゲスト"
            username = request.user.username if request.user.is_authenticated else "ゲスト"

            # 現在時刻を取得
            now = datetime.datetime.now()

            # テンプレートを使用してメール本文を生成
            context = {
                'username': username,
                'user_email': user_email,
                'subject': subject,
                'message': message,
                'now': now,
            }
            # 'accounts/contact_email.txt' テンプレートをコンテキストでレンダリング
            email_body = render_to_string('accounts/contact_email.txt', context)

            # メール送信
            try:
                # 送信先を settings.ADMINS に設定されたアドレスに変更する
                admin_emails = [admin[1] for admin in settings.ADMINS] # settings.ADMINSはタプルのリストなので、メールアドレスのみ抽出

                send_mail(
                    # 件名に '[問い合わせ]' を付加
                    subject=f'[問い合わせ] {subject}',
                    message=email_body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=admin_emails, # 管理者リストに送信
                    fail_silently=False, # 失敗時に例外を発生させる
                )
                # 送信成功後、完了ページにリダイレクト
                return redirect('accounts:contact_done')
            except Exception as e:
                # 送信失敗時の処理
                print(f"メール送信エラー: {e}")
                # ここでユーザーにエラーメッセージを表示する処理を追加することも可能

    else:
        # GETリクエストの場合、空のフォームを表示
        form = ContactForm()

    return render(request, 'accounts/contact.html', {'form': form, 'view_title': 'お問い合わせ'})

# --- お問い合わせ完了ビュー ---
def contact_done_view(request):
    # 完了テンプレートを表示するだけ
    return render(request, 'accounts/contact_done.html', {'view_title': 'お問い合わせ完了'})