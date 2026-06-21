from django.db import models
from django.contrib.auth.models import User


class AccountRecord(models.Model):
    TYPE_CHOICES = [
        ('income', '收入'),
        ('expense', '支出'),
    ]

    CATEGORY_CHOICES = [
        ('餐飲', '餐飲'),
        ('交通', '交通'),
        ('購物', '購物'),
        ('娛樂', '娛樂'),
        ('醫教', '醫教'),
        ('居家', '居家'),
        ('人情', '人情'),
        ('父母', '父母'),
        ('寵物', '寵物'),
        ('薪資', '薪資'),
        ('獎金', '獎金'),
        ('兼職', '兼職'),
    ]

    # 這筆資料屬於哪一位使用者
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='建立者')

    # 記帳類型：收入或支出
    record_type = models.CharField(max_length=10, choices=TYPE_CHOICES, verbose_name='記錄類型')

    # 記帳類別
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, verbose_name='類別')

    # 金額
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='金額')

    # 備註
    note = models.CharField(max_length=100, blank=True, verbose_name='備註')

    # 日期
    record_date = models.DateField(verbose_name='日期')

    # 時間
    record_time = models.TimeField(verbose_name='時間')

    # 建立時間
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-record_date', '-record_time', '-created_at']
        verbose_name = '記帳資料'
        verbose_name_plural = '記帳資料'

    def __str__(self):
        return f'{self.user.username} | {self.record_date} {self.category} {self.amount}'