from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from .models import User, Skill
from .models import User
from .forms import UserRegistrationForm, UserLoginForm
import json

def register_view(request):
    """Регистрация пользователя"""
    if request.method == 'POST':
        # ВЫВОДИМ ВСЕ ДАННЫЕ ДЛЯ ОТЛАДКИ
        print("=" * 50)
        print("POST данные получены:")
        for key, value in request.POST.items():
            print(f"  {key}: {value}")
        print("=" * 50)
        
        # Получаем данные из POST
        email = request.POST.get('email', '').strip()
        name = request.POST.get('name', '').strip()
        surname = request.POST.get('surname', '').strip()
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')
        
        # Проверки
        errors = []
        if not email:
            errors.append('Email обязателен')
        if not name:
            errors.append('Имя обязательно')
        if not surname:
            errors.append('Фамилия обязательна')
        if not phone:
            errors.append('Телефон обязателен')
        if not password:
            errors.append('Пароль обязателен')
        elif password != password2:
            errors.append('Пароли не совпадают')
        
        if errors:
            for error in errors:
                messages.error(request, error)
        else:
            # Создаем пользователя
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
        
    form = UserRegistrationForm()
    return render(request, 'users/register.html', {'form': form})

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
    
    form = UserLoginForm()
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.success(request, 'Вы вышли из системы')
    return redirect('projects:project_list')

def user_list(request):
    """Список пользователей с фильтрацией по навыкам"""
    users = User.objects.filter(is_active=True).order_by('-id')
    
    # Фильтрация по навыку
    skill_filter = request.GET.get('skill')
    if skill_filter:
        users = users.filter(skills__name__iexact=skill_filter)
    
    paginator = Paginator(users, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    all_skills = Skill.objects.all().order_by('name')
    
    return render(request, 'users/participants.html', {
        'page_obj': page_obj,
        'all_skills': all_skills,
        'active_skill': skill_filter
    })

def user_detail(request, pk):
    """Страница пользователя"""
    user_profile = get_object_or_404(User, pk=pk)
    return render(request, 'users/user-details.html', {'user': user_profile}) 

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

@login_required
def edit_profile_redirect(request):
    """Редирект на страницу редактирования профиля текущего пользователя"""
    return redirect('users:edit_profile', pk=request.user.pk)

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

def skills_autocomplete(request):
    """Автодополнение навыков для JS"""
    q = request.GET.get('q', '').strip()
    if not q:
        return JsonResponse([], safe=False)
    
    skills = Skill.objects.filter(name__icontains=q).order_by('name')[:10]
    data = [{'id': s.id, 'name': s.name} for s in skills]
    return JsonResponse(data, safe=False)


@login_required
def add_user_skill(request, pk):
    """Добавление навыка пользователю"""
    if request.user.pk != pk and not request.user.is_staff:
        return JsonResponse({'error': 'Нет прав'}, status=403)
    
    user_profile = get_object_or_404(User, pk=pk)
    
    # Пытаемся прочитать данные из JSON (если JS отправляет JSON)
    skill_id = None
    skill_name = None
    
    if request.content_type == 'application/json':
        try:
            data = json.loads(request.body)
            skill_id = data.get('skill_id')
            skill_name = data.get('name', '').strip()
        except:
            pass
    else:
        # Обычные POST данные
        skill_id = request.POST.get('skill_id')
        skill_name = request.POST.get('name', '').strip()
    
    print(f"skill_id={skill_id}, skill_name='{skill_name}'")
    
    if not skill_id and not skill_name:
        return JsonResponse({'error': 'Название навыка не может быть пустым'}, status=400)
    
    created = False
    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
    else:
        if not skill_name:
            return JsonResponse({'error': 'Название навыка не может быть пустым'}, status=400)
        skill, created = Skill.objects.get_or_create(name=skill_name)
    
    added = False
    if skill not in user_profile.skills.all():
        user_profile.skills.add(skill)
        added = True
    
    return JsonResponse({
        'skill_id': skill.id,
        'created': created,
        'added': added,
        'skills': [{'id': s.id, 'name': s.name} for s in user_profile.skills.all()]
    })


@login_required
def remove_user_skill(request, pk, skill_id):
    """Удаление навыка у пользователя"""
    if request.user.pk != pk and not request.user.is_staff:
        return JsonResponse({'error': 'Нет прав'}, status=403)
    
    user_profile = get_object_or_404(User, pk=pk)
    skill = get_object_or_404(Skill, pk=skill_id)
    
    user_profile.skills.remove(skill)
    
    return JsonResponse({
        'status': 'ok',
        'skills': [{'id': s.id, 'name': s.name} for s in user_profile.skills.all()]
    })