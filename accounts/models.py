from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        VIEWER = 'viewer', 'Зритель'
        AUTHOR = 'author', 'Автор'
        MODERATOR = 'moderator', 'Модератор'
        ADMIN = 'admin', 'Администратор'

    role = models.CharField(
        'Роль', max_length=20,
        choices=Role.choices, default=Role.VIEWER,
    )
    avatar = models.ImageField('Аватар', upload_to='avatars/', blank=True, null=True)
    bio = models.TextField('О себе', blank=True, max_length=500)

    @property
    def is_author(self):
        return self.role in (self.Role.AUTHOR, self.Role.ADMIN)

    @property
    def is_moderator(self):
        return self.role in (self.Role.MODERATOR, self.Role.ADMIN)

    def __str__(self):
        return self.username