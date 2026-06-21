from django import forms
from .models import AccountRecord
from datetime import date


class AccountRecordForm(forms.ModelForm):
    class Meta:
        model = AccountRecord
        fields = ['record_type', 'category', 'amount', 'note', 'record_date', 'record_time']
        widgets = {
            'record_type': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'note': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '可輸入備註'}),
            'record_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'record_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is None:
            raise forms.ValidationError('請輸入金額。')
        if amount <= 0:
            raise forms.ValidationError('金額必須大於 0。')
        return amount

    def clean_note(self):
        note = self.cleaned_data.get('note', '')
        if note and not note.strip():
            raise forms.ValidationError('備註不可只輸入空白。')
        return note

    def clean_record_date(self):
        record_date = self.cleaned_data.get('record_date')
        if record_date is None:
            raise forms.ValidationError('請選擇日期。')

        # 可依需求調整，這裡限制不能填今天之後的日期
        if record_date > date.today():
            raise forms.ValidationError('日期不能晚於今天。')
        return record_date

    def clean(self):
        cleaned_data = super().clean()
        record_type = cleaned_data.get('record_type')
        category = cleaned_data.get('category')

        income_categories = ['薪資', '獎金', '兼職']
        expense_categories = ['餐飲', '交通', '購物', '娛樂', '醫教', '居家', '人情', '父母', '寵物']

        if record_type == 'income' and category in expense_categories:
            raise forms.ValidationError('收入類型不能選擇支出類別。')

        if record_type == 'expense' and category in income_categories:
            raise forms.ValidationError('支出類型不能選擇收入類別。')

        return cleaned_data