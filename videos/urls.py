from django.urls import path
from . import views

app_name = 'videos'

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.upload_video, name='upload'),
    path('video/<int:pk>/', views.video_detail, name='detail'),
    path('video/<int:pk>/stream/', views.stream_video, name='stream'),
    path('video/<int:pk>/like/', views.toggle_like, name='toggle_like'), # <-- НОВОЕ
]