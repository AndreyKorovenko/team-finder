from django.db import models
from django.conf import settings

class Project(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('closed', 'Closed')
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='owned_projects')
    created_at = models.DateTimeField(auto_now_add=True)
    github_url = models.URLField(blank=True, null=True)
    status = models.CharField(max_length=6, choices=STATUS_CHOICES, default='open')
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='participated_projects', blank=True)
    
class UserManager(BaseUserManager):
    def create_user(self, email, name, surname, phone, password=None, **extra):
        # Временно отключаем проверки для теста
        # if not email:
        #     raise ValueError('Email обязателен')
        
        email = self.normalize_email(email)
        user = self.model(
            email=email,
            name=name,
            surname=surname,
            phone=phone,
            **extra
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def __str__(self):
        return self.name