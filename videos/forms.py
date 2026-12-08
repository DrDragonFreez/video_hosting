from django import forms
from .models import Video
from django.conf import settings


class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['title', 'description', 'category', 'video_file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название видео'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Описание'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'video_file': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def clean_video_file(self):
        video = self.cleaned_data.get('video_file')
        if video:
            # Проверка размера
            if video.size > settings.MAX_VIDEO_SIZE_MB * 1024 * 1024:
                raise forms.ValidationError(f"Файл слишком большой. Максимум {settings.MAX_VIDEO_SIZE_MB} МБ.")

            # Проверка расширения
            ext = '.' + video.name.split('.')[-1].lower()
            if ext not in settings.ALLOWED_VIDEO_EXTENSIONS:
                raise forms.ValidationError(
                    f"Неподдерживаемый формат. Разрешены: {', '.join(settings.ALLOWED_VIDEO_EXTENSIONS)}")

        return video