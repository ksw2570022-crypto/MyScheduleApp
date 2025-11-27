# shifts/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Shift
from .forms import ShiftForm
from datetime import date
import calendar
# paymentsアプリのモデルをインポートし、収支計算に利用
from payments.models import Payment
from django.db.models import Sum

# --- シフトカレンダービュー ---
@login_required
def shift_calendar_view(request):
    current_user = request.user
    today = date.today()

    try:
        # URLクエリから年、月を取得。なければ今日の日付を使用
        year = int(request.GET.get('year', today.year))
        month = int(request.GET.get('month', today.month))
    except ValueError:
        year = today.year
        month = today.month

    # 年月が範囲外の場合の調整
    if month > 12:
        month = 1
        year += 1
    elif month < 1:
        month = 12
        year -= 1

    current_month_date = date(year, month, 1)

    # - シフトデータの取得 -
    current_month_shifts = Shift.objects.filter(
        user=current_user,
        date__year=year,
        date__month=month
    ).order_by('date')

    shifts_by_date = {}
    total_income = 0
    # 日付ごとのシフトデータを辞書にまとめる
    for shift in current_month_shifts:
        date_str = shift.date.strftime('%Y-%m-%d')
        if date_str not in shifts_by_date:
            # 日付ごとのシフトリストを初期化
            shifts_by_date[date_str] = []
        shifts_by_date[date_str].append(shift)
        total_income += shift.estimated_income() # 月間予想収入合計を計算


    # - 支払いデータの取得と支出合計の計算 -
    # paymentsアプリのモデルを使用して、当月の支出合計を計算（収支サマリー用）
    current_month_payments = Payment.objects.filter(
        user=current_user,
        date__year=year,
        date__month=month
    )
    # 支払いのamountフィールドの合計値を集計。支払いがない場合はNone
    monthly_expense = current_month_payments.aggregate(Sum('amount'))['amount__sum'] or 0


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

    # 支払いカレンダーへのリンク情報
    other_calendar_url = 'payments:calendar'
    other_calendar_name = '支払いカレンダーへ'


    context = {
        'view_title': 'シフトカレンダー',
        'current_month_date': current_month_date,
        'current_month': current_month_date.month,
        'month_calendar': month_calendar,
        'shifts_by_date': shifts_by_date,
        # サマリー情報
        'monthly_income_shift_expected': total_income, # シフトから計算された収入
        'monthly_expense': monthly_expense, # 支払いから計算された支出
        # ページネーション（月移動）
        'prev_year': prev_year,
        'prev_month': prev_month,
        'next_year': next_year,
        'next_month': next_month,
        # カレンダー切り替え
        'other_calendar_url': other_calendar_url,
        'other_calendar_name': other_calendar_name,
    }
    return render(request, 'shifts/calendar.html', context)

# --- シフト登録ビュー ---
@login_required
def add_shift(request):
    # URLクエリから日付を取得し、フォームの初期値として設定
    initial_date = request.GET.get('date')
    initial_data = {}
    if initial_date:
        initial_data['date'] = initial_date

    if request.method == 'POST':
        form = ShiftForm(request.POST)
        if form.is_valid():
            shift = form.save(commit=False)
            shift.user = request.user # ログインユーザーを登録
            shift.save()
            return redirect('shifts:calendar')
    else:
        # GETリクエストの場合、初期データ付きのフォームを表示
        form = ShiftForm(initial=initial_data)

    context = {
        'form': form,
        'view_title': 'シフト登録',
    }
    return render(request, 'shifts/shift_form.html', context)


# --- シフト修正ビュー (削除ボタン表示のために shift_id と is_modify を渡す) ---
@login_required
def modify_shift(request, shift_id):
    # ログインユーザーが所有するシフトのみを取得 (セキュリティ対策)
    shift = get_object_or_404(Shift, pk=shift_id, user=request.user)

    if request.method == 'POST':
        # インスタンスを渡すことで既存データを更新する
        form = ShiftForm(request.POST, instance=shift)
        if form.is_valid():
            form.save()
            return redirect('shifts:calendar')
    else:
        # GETリクエストの場合、既存のデータでフォームを初期化
        form = ShiftForm(instance=shift)

    context = {
        'form': form,
        'view_title': 'シフト修正',
        'is_modify': True,      # テンプレートで削除ボタンの表示制御に使用
        'shift_id': shift_id,   # テンプレートで削除フォームのURL作成に使用
    }
    return render(request, 'shifts/shift_form.html', context)

# --- シフト削除ビュー ---
@login_required
def delete_shift(request, shift_id):
    # ログインユーザーが所有するシフトのみを取得
    shift = get_object_or_404(Shift, pk=shift_id, user=request.user)

    if request.method == 'POST':
        shift.delete()
        return redirect('shifts:calendar')

    # GETリクエストの場合（直接アクセスを防ぐ）、カレンダーへリダイレクト
    return redirect('shifts:calendar')