# payments/forms.py

from django import forms
from .models import Payment

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        # userはログインユーザーを自動で設定するため、ここでは含めない
        fields = ('date', 'payee', 'amount')
        widgets = {
            # HTML5のDate Input（カレンダーピッカー）を使用
            'date': forms.DateInput(attrs={'type': 'date'}),
        }