from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from PIL import Image, ImageDraw, ImageFont
import random
import os
from io import BytesIO
from django.core.files.base import ContentFile
from django.utils import timezone 

class UserManager(BaseUserManager):
    def create_user(self, email, name, surname, phone, password=None, **extra):
        if not email:
            raise ValueError('Email обязателен')
        if not name:
            raise ValueError('Имя обязательно')
        if not surname:
            raise ValueError('Фамилия обязательна')
        if not phone:
            raise ValueError('Телефон обязателен')
        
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
    
    def create_superuser(self, email, name, surname, phone, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        return self.create_user(email, name, surname, phone, password, **extra)

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=124)
    surname = models.CharField(max_length=124)
    avatar = models.ImageField(upload_to='avatars/', default='avatars/default.png')
    phone = models.CharField(max_length=12, unique=True)
    github_url = models.URLField(blank=True, null=True)
    about = models.TextField(max_length=256, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    
    
    skills = models.ManyToManyField('Skill', related_name='users', blank=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname', 'phone']
    
    objects = UserManager()
    
    def save(self, *args, **kwargs):
        if not self.pk and not self.avatar:
            self.avatar = self.generate_avatar()
        super().save(*args, **kwargs)
    
    def generate_avatar(self):
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6']
        color = random.choice(colors)
        img = Image.new('RGB', (100, 100), color=color)
        draw = ImageDraw.Draw(img)
        
        # Первая буква имени (заглавная)
        text = self.name[0].upper() if self.name else 'U'
        
        # Используем шрифт по умолчанию
        try:
            font = ImageFont.truetype("arial.ttf", 50)
        except:
            font = ImageFont.load_default()
        
        # Центрируем текст
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (100 - text_width) // 2
        y = (100 - text_height) // 2
        
        draw.text((x, y), text, fill='white', font=font)
        
        # Сохраняем в память
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        
        return ContentFile(buffer.getvalue(), f'avatar_{self.email}.png')
    
    def __str__(self):
        return f"{self.name} {self.surname}"

class Skill(models.Model):
    name = models.CharField(max_length=124, unique=True)
    
    def __str__(self):
        return self.name