from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404, JsonResponse
from django.conf import settings
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.utils import timezone
import os

from .models import Video, Comment, Like
from .forms import VideoUploadForm
from .services import process_video


def index(request):
    # Поиск
    query = request.GET.get('q', '')
    videos = Video.objects.filter(status=Video.Status.PUBLISHED)
    if query:
        videos = videos.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )
    videos = videos.order_by('-created_at')
    return render(request, 'videos/index.html', {'videos': videos, 'query': query})


@login_required
def upload_video(request):
    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.author = request.user
            video.save()

            if request.user.role == 'viewer':
                request.user.role = 'author'
                request.user.save()
            # Обработка FFmpeg
            process_video(video)

            messages.success(request, 'Видео успешно загружено и отправлено на модерацию!')
            return redirect('videos:index')
    else:
        form = VideoUploadForm()
    return render(request, 'videos/upload.html', {'form': form})


def video_detail(request, pk):
    video = get_object_or_404(Video, pk=pk)
    # Простые просмотры (считаем только для опубликованных)
    if video.status == Video.Status.PUBLISHED:
        video.views_count += 1
        video.save(update_fields=['views_count'])

    # Добавление комментария
    if request.method == 'POST' and request.user.is_authenticated:
        text = request.POST.get('text')
        if text:
            Comment.objects.create(video=video, author=request.user, text=text)
            return redirect('videos:detail', pk=pk)

    # Проверка лайкнул ли текущий пользователь
    user_liked = False
    if request.user.is_authenticated:
        user_liked = Like.objects.filter(video=video, user=request.user).exists()

    return render(request, 'videos/detail.html', {
        'video': video,
        'user_liked': user_liked
    })


def stream_video(request, pk):
    """Отдача видео с поддержкой перемотки (Range Requests)."""
    video = get_object_or_404(Video, pk=pk)
    file_path = video.video_file.path
    if not os.path.exists(file_path):
        raise Http404("Видеофайл не найден")

    response = FileResponse(open(file_path, 'rb'), content_type='video/mp4')
    response['Accept-Ranges'] = 'bytes'
    return response


@login_required
@require_POST
def toggle_like(request, pk):
    """Обработчик AJAX-запроса для лайка."""
    video = get_object_or_404(Video, pk=pk)
    like, created = Like.objects.get_or_create(video=video, user=request.user)

    if not created:
        # Если лайк уже был - удаляем (дизлайк)
        like.delete()
        liked = False
    else:
        liked = True

    return JsonResponse({
        'liked': liked,
        'total_likes': video.likes.count()
    })