# payments/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required # ログイン必須
from .models import Payment
from .forms import PaymentForm
# shiftsアプリのモデルをインポートし、収支計算に利用
from shifts.models import Shift
from datetime import date
import calendar
from django.db.models import Sum # 合計値の集計に使用

# --- 支払いカレンダービュー ---
@login_required
def payment_calendar_view(request):
    current_user = request.user
    today = date.today()

    try:
        # URLクエリから年、月を取得。なければ今日の日付を使用
        year = int(request.GET.get('year', today.year))
        month = int(request.GET.get('month', today.month))
    except ValueError:
        year = today.year
        month = today.month

    # 年月が範囲外の場合の調整（例：month=13 -> month=1, year+1）
    if month > 12:
        month = 1
        year += 1
    elif month < 1:
        month = 12
        year -= 1

    current_month_date = date(year, month, 1)

    # - 支払いデータの取得 -
    current_month_payments = Payment.objects.filter(
        user=current_user,
        date__year=year,
        date__month=month
    ).order_by('date')

    # 日付ごとの支払いデータを辞書にまとめる (テンプレートでの表示を容易にするため)
    payments_by_date = {}
    monthly_expense = 0
    for payment in current_month_payments:
        date_str = payment.date.strftime('%Y-%m-%d')
        if date_str not in payments_by_date:
            payments_by_date[date_str] = []
        payments_by_date[date_str].append(payment)
        monthly_expense += payment.amount # 月間支払い合計を計算

    # - シフトデータの取得と予想収入の計算 -
    # シフトアプリのモデルを使用して、当月の予想収入合計を計算（収支サマリー用）
    current_month_shifts = Shift.objects.filter(
        user=current_user,
        date__year=year,
        date__month=month
    )

    monthly_income_shift_expected = 0
    # シフト一つ一つについて予想収入を計算し合計
    for shift in current_month_shifts:
        monthly_income_shift_expected += shift.estimated_income()


    # - カレンダーの生成 -
    # 日曜日始まり (firstweekday=6) のカレンダーを作成
    cal = calendar.Calendar(firstweekday=6)
    # 月間カレンダーのデータ (日付と曜日)
    month_calendar = cal.monthdatescalendar(year, month)

    # - 前月・次月リンク用のデータ -
    prev_month = month - 1
    prev_year = year
    if prev_month < 1:
        prev_month = 12
        prev_year -= 1

    next_month = month + 1
    next_year = year
    if next_month > 12:
        next_month = 1
        next_year += 1

    # シフトカレンダーへのリンク情報
    other_calendar_url = 'shifts:calendar'
    other_calendar_name = 'シフトカレンダーへ'

    context = {
        'view_title': '支払いカレンダー',
        'current_month_date': current_month_date,
        'current_month': current_month_date.month,
        'month_calendar': month_calendar,
        'payments_by_date': payments_by_date,
        # サマリー情報
        'monthly_expense': monthly_expense,
        'monthly_income_shift_expected': monthly_income_shift_expected,
        # ページネーション（月移動）
        'prev_year': prev_year,
        'prev_month': prev_month,
        'next_year': next_year,
        'next_month': next_month,
        # カレンダー切り替え
        'other_calendar_url': other_calendar_url,
        'other_calendar_name': other_calendar_name,
    }
    return render(request, 'payments/calendar.html', context)


# --- 支払い登録ビュー ---
@login_required
def add_payment(request):
    # URLクエリから日付を取得し、フォームの初期値として設定
    initial_date = request.GET.get('date')
    initial_data = {}
    if initial_date:
        initial_data['date'] = initial_date

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.user = request.user # ログインユーザーを登録
            payment.save()
            return redirect('payments:calendar')
    else:
        # GETリクエストの場合、初期データ付きのフォームを表示
        form = PaymentForm(initial=initial_data)

    context = {
        'form': form,
        'view_title': '支払い登録',
    }
    return render(request, 'payments/add_payment.html', context)


# --- 支払い修正ビュー ---
@login_required
def modify_payment(request, payment_id):
    # ログインユーザーが所有する支払いのみを取得（404エラーの場合は例外を発生）
    payment = get_object_or_404(Payment, pk=payment_id, user=request.user)

    if request.method == 'POST':
        # 既存インスタンスを渡すことで更新を行う
        form = PaymentForm(request.POST, instance=payment)
        if form.is_valid():
            form.save()
            return redirect('payments:calendar')
    else:
        # GETリクエストの場合、既存データでフォームを初期化
        form = PaymentForm(instance=payment)

    context = {
        'form': form,
        'view_title': '支払い修正',
        'is_modify': True, # テンプレートで削除ボタンの表示制御に使用
        'payment_id': payment_id,
    }
    return render(request, 'payments/payment_form.html', context)

# --- 支払い削除ビュー ---
@login_required
def delete_payment(request, payment_id):
    # ログインユーザーが所有する支払いのみを取得
    payment = get_object_or_404(Payment, pk=payment_id, user=request.user)

    if request.method == 'POST':
        payment.delete()
        return redirect('payments:calendar')

    # GETリクエストの場合（直接アクセスを防ぐ）、カレンダーへリダイレクト
    return redirect('payments:calendar')