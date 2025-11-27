from django.contrib import admin
from .models import Payment

# Paymentモデルを管理サイトに登録
admin.site.register(Payment)