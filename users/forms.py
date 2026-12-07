from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label='الاسم', max_length=150, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'first_name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'اسم المستخدم'
        self.fields['username'].widget.attrs['placeholder'] = 'username'
        self.fields['password1'].label = 'كلمة المرور'
        self.fields['password2'].label = 'تأكيد كلمة المرور'
        self.fields['first_name'].widget.attrs['placeholder'] = 'اسمك (اختياري)'


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'اسم المستخدم'
        self.fields['username'].widget.attrs['placeholder'] = 'username'
        self.fields['password'].label = 'كلمة المرور'
        self.fields['password'].widget.attrs['placeholder'] = '••••••••'
