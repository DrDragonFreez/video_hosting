# videos/admin.py
from django.contrib import admin
from .models import Category, Video, Comment, Like


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status',
                    'views_count', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'description')
    actions = ['publish_videos', 'reject_videos']

    @admin.action(description='Опубликовать выбранные видео')
    def publish_videos(self, request, queryset):
        from django.utils import timezone
        queryset.update(status=Video.Status.PUBLISHED,
                        published_at=timezone.now())

    @admin.action(description='Отклонить выбранные видео')
    def reject_videos(self, request, queryset):
        queryset.update(status=Video.Status.REJECTED)


admin.site.register(Comment)
admin.site.register(Like)