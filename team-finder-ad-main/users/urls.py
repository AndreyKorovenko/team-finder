from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('list/', views.user_list, name='user_list'),
    path('change-password/', views.change_password, name='change_password'),
    path('<int:pk>/', views.user_detail, name='user_detail'),
    path('<int:pk>/edit/', views.edit_profile, name='edit_profile'),
    path('edit-profile/', views.edit_profile_redirect, name='edit_profile_redirect'),
    path('skills/', views.skills_autocomplete, name='skills_autocomplete'),
    path('<int:pk>/skills/add/', views.add_user_skill, name='add_skill'),
    path('<int:pk>/skills/<int:skill_id>/remove/', views.remove_user_skill, name='remove_skill'),
]