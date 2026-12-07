from django import forms

from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer_name', 'phone', 'address', 'notes']
        widgets = {
            'customer_name': forms.TextInput(attrs={'placeholder': 'الاسم بالكامل'}),
            'phone': forms.TextInput(attrs={'placeholder': '01xxxxxxxxx', 'inputmode': 'tel'}),
            'address': forms.Textarea(
                attrs={'rows': 3, 'placeholder': 'المحافظة، المدينة، الشارع، رقم العمارة'}
            ),
            'notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'أي تفاصيل إضافية (اختياري)'}),
        }

    def clean_phone(self):
        phone = (self.cleaned_data['phone'] or '').strip()
        digits = [c for c in phone if c.isdigit()]
        if len(digits) < 8:
            raise forms.ValidationError('رقم الهاتف غير صحيح.')
        return phone
