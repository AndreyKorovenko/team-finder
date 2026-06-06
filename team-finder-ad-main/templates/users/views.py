from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import User

def register_view(request):
    """Регистрация пользователя"""
    if request.method == 'POST':
        email = request.POST.get('email')
        name = request.POST.get('name')
        surname = request.POST.get('surname')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
        if password != password2:
            messages.error(request, 'Пароли не совпадают')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email уже используется')
        elif User.objects.filter(phone=phone).exists():
            messages.error(request, 'Телефон уже используется')
        else:
            user = User.objects.create_user(
                email=email,
                name=name,
                surname=surname,
                phone=phone,
                password=password
            )
            login(request, user)
            messages.success(request, 'Регистрация успешна!')
            return redirect('projects:project_list')
    
    return render(request, 'users/register.html')

def login_view(request):
    """Вход пользователя"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Добро пожаловать!')
            return redirect('projects:project_list')
        else:
            messages.error(request, 'Неверный email или пароль')
    
    return render(request, 'users/login.html')

def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.success(request, 'Вы вышли из системы')
    return redirect('projects:project_list')

def user_detail(request, pk):
    """Страница пользователя"""
    user_profile = get_object_or_404(User, pk=pk)
    return render(request, 'users/user-details.html', {'user_profile': user_profile})

@login_required
def edit_profile(request, pk):
    """Редактирование профиля"""
    if request.user.pk != pk and not request.user.is_staff:
        messages.error(request, 'Нет прав для редактирования')
        return redirect('users:user_detail', pk=pk)
    
    user_profile = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        user_profile.name = request.POST.get('name', user_profile.name)
        user_profile.surname = request.POST.get('surname', user_profile.surname)
        user_profile.about = request.POST.get('about', user_profile.about)
        user_profile.phone = request.POST.get('phone', user_profile.phone)
        user_profile.github_url = request.POST.get('github_url', user_profile.github_url)
        
        if request.FILES.get('avatar'):
            user_profile.avatar = request.FILES['avatar']
        
        user_profile.save()
        messages.success(request, 'Профиль обновлен!')
        return redirect('users:user_detail', pk=pk)
    
    return render(request, 'users/edit_profile.html', {'user': user_profile})

def user_list(request):
    """Список пользователей"""
    users = User.objects.filter(is_active=True).order_by('-id')
    paginator = Paginator(users, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'users/participants.html', {'participants': page_obj})

@login_required
def change_password(request):
    """Смена пароля"""
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')
        
        if not request.user.check_password(old_password):
            messages.error(request, 'Неверный старый пароль')
        elif new_password1 != new_password2:
            messages.error(request, 'Новые пароли не совпадают')
        else:
            request.user.set_password(new_password1)
            request.user.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, 'Пароль успешно изменен!')
            return redirect('users:user_detail', pk=request.user.pk)
    
    return render(request, 'users/change_password.html')