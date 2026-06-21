from django.urls import path
from . import views

app_name = "account_book"

urlpatterns = [
    path("", views.home, name="home"),
    path("add/", views.add_record, name="add_record"),
    path("records/", views.record_list, name="record_list"),
    path("reports/", views.report_page, name="report_page"),
    path("delete/<int:pk>/", views.delete_record, name="delete_record"),

    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    path("api/records/", views.RecordListCreateAPIView.as_view(), name="api_records"),
    path("api/records/<int:pk>/", views.RecordRetrieveUpdateDestroyAPIView.as_view(), name="api_record_detail"),
    path("api/reports/monthly/", views.MonthlyReportAPIView.as_view(), name="api_monthly_report"),

    path("api-demo/records/", views.api_records_page, name="api_demo_records"),
    path("api-demo/reports/", views.api_reports_page, name="api_demo_reports"),
]