from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib import messages
from django.http import JsonResponse
from .models import Project
from .forms import ProjectForm

def project_list(request):
    """Главная страница со списком проектов"""
    projects = Project.objects.filter(status='open').order_by('-created_at')
    paginator = Paginator(projects, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'projects/project_list.html', {'page_obj': page_obj})

def project_detail(request, pk):
    """Страница конкретного проекта"""
    project = get_object_or_404(Project, pk=pk)
    return render(request, 'projects/project-details.html', {'project': project})

@login_required
def create_project(request):
    """Создание нового проекта"""
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        github_url = request.POST.get('github_url', '')
        status = request.POST.get('status', 'open')
        
        if name:
            project = Project.objects.create(
                name=name,
                description=description,
                github_url=github_url,
                status=status,
                owner=request.user
            )
            project.participants.add(request.user)
            messages.success(request, 'Проект успешно создан!')
            return redirect('projects:project_detail', pk=project.pk)  # Изменено
        else:
            messages.error(request, 'Название проекта обязательно')
    
    return render(request, 'projects/create-project.html', {'is_edit': False})

@login_required
def edit_project(request, pk):
    """Редактирование проекта"""
    project = get_object_or_404(Project, pk=pk)
    
    if project.owner != request.user and not request.user.is_staff:
        messages.error(request, 'У вас нет прав для редактирования этого проекта')
        return redirect('projects:project_detail', pk=pk)  # Изменено
    
    if request.method == 'POST':
        project.name = request.POST.get('name', project.name)
        project.description = request.POST.get('description', project.description)
        project.github_url = request.POST.get('github_url', project.github_url)
        project.status = request.POST.get('status', project.status)
        project.save()
        messages.success(request, 'Проект успешно обновлен!')
        return redirect('projects:project_detail', pk=project.pk)  # Изменено
    
    return render(request, 'projects/create-project.html', {'is_edit': True, 'project': project})

@login_required
def toggle_participate(request, pk):
    """Добавление/удаление участника проекта"""
    project = get_object_or_404(Project, pk=pk)
    
    if request.user in project.participants.all():
        project.participants.remove(request.user)
        is_participating = False
    else:
        project.participants.add(request.user)
        is_participating = True
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'ok',
            'is_participating': is_participating,
            'participants_count': project.participants.count()
        })
    
    return redirect('projects:project_detail', pk=pk)  # Изменено

@login_required
def complete_project(request, pk):
    """Завершение проекта"""
    project = get_object_or_404(Project, pk=pk)
    
    if project.owner != request.user and not request.user.is_staff:
        return JsonResponse({'status': 'error', 'message': 'Нет прав'}, status=403)
    
    if project.status == 'open':
        project.status = 'closed'
        project.save()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok', 'project_status': 'closed'})
    
    return redirect('projects:project_detail', pk=pk)  # Изменено