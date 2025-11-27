# shifts/forms.py

from django import forms
from .models import Shift

class ShiftForm(forms.ModelForm):
    class Meta:
        model = Shift
        fields = ['date', 'location', 'start_time', 'end_time', 'hourly_wage']
        widgets = {
            # Date Inputを使用して日付入力欄を表示
            'date': forms.DateInput(attrs={'type': 'date'}),
            # Time Inputを使用して時刻入力欄を表示
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            # Time Inputを使用して時刻入力欄を表示
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }