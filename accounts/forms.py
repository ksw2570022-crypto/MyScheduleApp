# accounts/forms.py

from django import forms

class ContactForm(forms.Form):
    # 問い合わせ者の名前はログインユーザー名を使用するため、フォームには含めない
    email = forms.EmailField(
        label='メールアドレス',
        # HTMLのplaceholder属性を設定し、入力例を提示
        widget=forms.EmailInput(attrs={'placeholder': '返信用のメールアドレスを入力してください'})
    )
    subject = forms.CharField(
        label='件名',
        max_length=100
    )
    message = forms.CharField(
        label='お問い合わせ内容',
        # テキストエリアウィジェットを使用して複数行の入力を可能にする
        widget=forms.Textarea
    )