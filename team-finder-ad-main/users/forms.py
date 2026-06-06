from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from .models import User, Skill
import re

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Подтверждение пароля')
    
    class Meta:
        model = User
        fields = ('email', 'name', 'surname', 'phone')
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            # Приводим к формату +7XXXXXXXXXX
            if phone.startswith('8'):
                phone = '+7' + phone[1:]
            # Проверяем формат
            if not re.match(r'^\+7\d{10}$', phone):
                raise forms.ValidationError('Телефон должен быть в формате +7XXXXXXXXXX или 8XXXXXXXXXX')
            
            # Проверяем уникальность
            if User.objects.filter(phone=phone).exists():
                raise forms.ValidationError('Пользователь с таким телефоном уже существует')
        return phone
    
    def clean_password2(self):
        password = self.cleaned_data.get('password')
        password2 = self.cleaned_data.get('password2')
        if password and password2 and password != password2:
            raise forms.ValidationError('Пароли не совпадают')
        return password2

class UserLoginForm(forms.Form):
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={'class': 'form-control'}))

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('name', 'surname', 'avatar', 'about', 'phone', 'github_url')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'surname': forms.TextInput(attrs={'class': 'form-control'}),
            'about': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'github_url': forms.URLInput(attrs={'class': 'form-control'}),
        }
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            # Приводим к формату +7XXXXXXXXXX
            if phone.startswith('8'):
                phone = '+7' + phone[1:]
            # Проверяем формат
            if not re.match(r'^\+7\d{10}$', phone):
                raise forms.ValidationError('Телефон должен быть в формате +7XXXXXXXXXX или 8XXXXXXXXXX')
            
            # Проверяем уникальность (исключая текущего пользователя)
            if User.objects.exclude(pk=self.instance.pk).filter(phone=phone).exists():
                raise forms.ValidationError('Пользователь с таким телефоном уже существует')
        return phone
    
    def clean_github_url(self):
        url = self.cleaned_data.get('github_url')
        if url and 'github.com' not in url:
            raise forms.ValidationError('Ссылка должна вести на GitHub')
        return url

class ChangePasswordForm(PasswordChangeForm):
    old_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Старый пароль')
    new_password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Новый пароль')
    new_password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Подтверждение пароля')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ['old_password', 'new_password1', 'new_password2']:
            self.fields[field_name].widget.attrs.update({'class': 'form-control'})