from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count
from datetime import datetime
from .models import AccountRecord
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import AccountRecordSerializer


def add_bootstrap_class(form):
    for field_name, field in form.fields.items():
        existing_class = field.widget.attrs.get("class", "")
        field.widget.attrs["class"] = (existing_class + " form-control").strip()
    return form


@login_required
def home(request):
    now = datetime.now()
    year = int(request.GET.get("year", now.year))
    month = int(request.GET.get("month", now.month))

    records = AccountRecord.objects.filter(
        user=request.user,
        record_date__year=year,
        record_date__month=month
    )

    total_income = records.filter(record_type="income").aggregate(
        total=Sum("amount")
    )["total"] or 0

    total_expense = records.filter(record_type="expense").aggregate(
        total=Sum("amount")
    )["total"] or 0

    balance = total_income - total_expense

    expense_by_category = records.filter(record_type="expense").values("category").annotate(
        total=Sum("amount")
    ).order_by("-total")

    income_by_category = records.filter(record_type="income").values("category").annotate(
        total=Sum("amount")
    ).order_by("-total")

    context = {
        "year": year,
        "month": month,
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
        "expense_by_category": expense_by_category,
        "income_by_category": income_by_category,
    }
    return render(request, "home.html", context)


@login_required
def add_record(request):
    from .forms import AccountRecordForm

    if request.method == "POST":
        form = AccountRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.user = request.user
            record.save()
            return redirect("account_book:record_list")
    else:
        form = AccountRecordForm()

    return render(request, "add_record.html", {"form": form})


@login_required
def record_list(request):
    import calendar
    from datetime import date

    now = datetime.now()
    year = int(request.GET.get("year", now.year))
    month = int(request.GET.get("month", now.month))
    day = request.GET.get("day")

    cal = calendar.Calendar(firstweekday=0)
    month_days = list(cal.monthdatescalendar(year, month))

    monthly_records = AccountRecord.objects.filter(
        user=request.user,
        record_date__year=year,
        record_date__month=month
    ).order_by("-record_date", "-record_time")

    total_income = monthly_records.filter(record_type="income").aggregate(
        total=Sum("amount")
    )["total"] or 0

    total_expense = monthly_records.filter(record_type="expense").aggregate(
        total=Sum("amount")
    )["total"] or 0

    balance = total_income - total_expense

    daily_summary = {}
    for week in month_days:
        for d in week:
            records = monthly_records.filter(record_date=d)

            income = records.filter(record_type="income").aggregate(
                total=Sum("amount")
            )["total"] or 0

            expense = records.filter(record_type="expense").aggregate(
                total=Sum("amount")
            )["total"] or 0

            if income > 0 or expense > 0:
                daily_summary[d] = {
                    "income": income,
                    "expense": expense
                }

    selected_date = None
    records = monthly_records

    if day:
        selected_date = date(year, month, int(day))
        records = monthly_records.filter(record_date=selected_date)

    prev_month = month - 1
    prev_year = year
    if prev_month == 0:
        prev_month = 12
        prev_year -= 1

    next_month = month + 1
    next_year = year
    if next_month == 13:
        next_month = 1
        next_year += 1

    context = {
        "year": year,
        "month": month,
        "month_days": month_days,
        "daily_summary": daily_summary,
        "records": records,
        "selected_date": selected_date,
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
        "prev_year": prev_year,
        "prev_month": prev_month,
        "next_year": next_year,
        "next_month": next_month,
    }
    return render(request, "records.html", context)


@login_required
def report_page(request):
    now = datetime.now()
    year = int(request.GET.get("year", now.year))
    month = int(request.GET.get("month", now.month))

    records = AccountRecord.objects.filter(
        user=request.user,
        record_date__year=year,
        record_date__month=month
    )

    total_income = records.filter(record_type="income").aggregate(
        total=Sum("amount")
    )["total"] or 0

    total_expense = records.filter(record_type="expense").aggregate(
        total=Sum("amount")
    )["total"] or 0

    balance = total_income - total_expense

    expense_by_category = list(
        records.filter(record_type="expense")
        .values("category")
        .annotate(
            total=Sum("amount"),
            count=Count("id")
        )
        .order_by("-total")
    )

    income_by_category = list(
        records.filter(record_type="income")
        .values("category")
        .annotate(
            total=Sum("amount"),
            count=Count("id")
        )
        .order_by("-total")
    )

    for item in expense_by_category:
        item["total"] = float(item["total"] or 0)
        item["count"] = int(item["count"] or 0)

    for item in income_by_category:
        item["total"] = float(item["total"] or 0)
        item["count"] = int(item["count"] or 0)

    chart_colors = [
        "#6ea8fe",
        "#ffd166",
        "#ff8fab",
        "#95d5b2",
        "#cdb4db",
        "#f4a261",
        "#90e0ef",
        "#84a59d",
    ]

    def build_chart_data(data):
        total_amount = sum(item["total"] for item in data)

        if total_amount <= 0:
            return [], ""

        chart_items = []
        gradient_parts = []
        current_percent = 0.0

        for index, item in enumerate(data):
            color = chart_colors[index % len(chart_colors)]
            percent = round((item["total"] / total_amount) * 100, 1)

            start = round(current_percent, 1)
            end = round(current_percent + percent, 1)

            if index == len(data) - 1:
                end = 100.0
                percent = round(100.0 - start, 1)

            chart_item = {
                "category": item["category"],
                "total": item["total"],
                "count": item["count"],
                "percent": percent,
                "color": color,
            }
            chart_items.append(chart_item)

            gradient_parts.append(f"{color} {start}% {end}%")
            current_percent = end

        chart_style = f"conic-gradient({', '.join(gradient_parts)})"
        return chart_items, chart_style

    expense_chart_items, expense_chart_style = build_chart_data(expense_by_category)
    income_chart_items, income_chart_style = build_chart_data(income_by_category)

    prev_month = month - 1
    prev_year = year
    if prev_month == 0:
        prev_month = 12
        prev_year -= 1

    next_month = month + 1
    next_year = year
    if next_month == 13:
        next_month = 1
        next_year += 1

    context = {
        "year": year,
        "month": month,
        "prev_year": prev_year,
        "prev_month": prev_month,
        "next_year": next_year,
        "next_month": next_month,
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
        "expense_by_category": expense_by_category,
        "income_by_category": income_by_category,
        "expense_chart_items": expense_chart_items,
        "income_chart_items": income_chart_items,
        "expense_chart_style": expense_chart_style,
        "income_chart_style": income_chart_style,
    }

    return render(request, "reports.html", context)


@login_required
def delete_record(request, pk):
    record = get_object_or_404(AccountRecord, pk=pk, user=request.user)
    record.delete()
    return redirect("account_book:record_list")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("account_book:home")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        form = add_bootstrap_class(form)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("account_book:home")
    else:
        form = UserCreationForm()
        form = add_bootstrap_class(form)

    return render(request, "register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("account_book:home")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        form = add_bootstrap_class(form)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("account_book:home")
    else:
        form = AuthenticationForm()
        form = add_bootstrap_class(form)

    return render(request, "login.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    return redirect("account_book:login")


@login_required
def api_records_page(request):
    return render(request, "api_records.html")


@login_required
def api_reports_page(request):
    now = datetime.now()
    context = {
        "default_year": now.year,
        "default_month": now.month,
    }
    return render(request, "api_reports.html", context)


class RecordListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = AccountRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return AccountRecord.objects.filter(
            user=self.request.user
        ).order_by("-record_date", "-record_time")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RecordRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AccountRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return AccountRecord.objects.filter(user=self.request.user)


class MonthlyReportAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        now = datetime.now()
        year = int(request.GET.get("year", now.year))
        month = int(request.GET.get("month", now.month))

        records = AccountRecord.objects.filter(
            user=request.user,
            record_date__year=year,
            record_date__month=month
        )

        total_income = records.filter(record_type="income").aggregate(
            total=Sum("amount")
        )["total"] or 0

        total_expense = records.filter(record_type="expense").aggregate(
            total=Sum("amount")
        )["total"] or 0

        balance = total_income - total_expense

        expense_by_category = list(
            records.filter(record_type="expense")
            .values("category")
            .annotate(
                total=Sum("amount"),
                count=Count("id")
            )
            .order_by("-total")
        )

        income_by_category = list(
            records.filter(record_type="income")
            .values("category")
            .annotate(
                total=Sum("amount"),
                count=Count("id")
            )
            .order_by("-total")
        )

        data = {
            "year": year,
            "month": month,
            "total_income": float(total_income),
            "total_expense": float(total_expense),
            "balance": float(balance),
            "expense_by_category": [
                {
                    "category": item["category"],
                    "total": float(item["total"] or 0),
                    "count": item["count"],
                }
                for item in expense_by_category
            ],
            "income_by_category": [
                {
                    "category": item["category"],
                    "total": float(item["total"] or 0),
                    "count": item["count"],
                }
                for item in income_by_category
            ],
        }

        return Response(data)