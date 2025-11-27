# shifts/models.py

from django.db import models
from django.conf import settings
from datetime import time, datetime, timedelta

class Shift(models.Model):
    # ユーザーとシフト情報を1対多で関連付け
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField(verbose_name='日付')
    location = models.CharField(max_length=100, verbose_name='勤務地')
    start_time = models.TimeField(verbose_name='開始時刻')
    end_time = models.TimeField(verbose_name='終了時刻')
    hourly_wage = models.IntegerField(verbose_name='時給')

    class Meta:
        verbose_name = 'シフト'
        verbose_name_plural = 'シフト'
        # 新しい日付順にデータをソート
        ordering = ['-date', 'start_time']

    def __str__(self):
        return f"{self.date} {self.location} ({self.start_time} - {self.end_time})"

    # --- 勤務時間の計算 (時/分に基づき小数時間で計算) ---
    def duration_hours(self):
        # 日をまたぐシフト（例: 23:00 - 02:00）には対応していない。


        # 差分を計算
        duration = (self.end_time.hour - self.start_time.hour) + \
                   (self.end_time.minute - self.start_time.minute) / 60

        # 計算結果が負になった場合は0時間
        return max(0, duration)


    # --- 予想収入の計算 ---
    def estimated_income(self):
        # duration_hours()で計算された勤務時間 (小数) に時給を掛ける
        # round()で四捨五入して整数に
        return round(self.duration_hours() * self.hourly_wage)