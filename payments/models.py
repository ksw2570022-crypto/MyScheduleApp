# payments/models.py

from django.db import models
from django.conf import settings

class Payment(models.Model):
    # ユーザーと支払い情報を1対多で関連付け（ユーザー削除時に支払いも削除）
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField(verbose_name='日付')
    payee = models.CharField(max_length=100, verbose_name='支払先')
    amount = models.IntegerField(verbose_name='金額') # 整数での金額を想定
    memo = models.TextField(blank=True, verbose_name='メモ') # 任意入力

    class Meta:
        verbose_name = '支払い'
        verbose_name_plural = '支払い'
        # 新しい日付順にデータをソート
        ordering = ['-date']

    def __str__(self):
        return f"{self.date} - {self.payee} ({self.amount}円)"