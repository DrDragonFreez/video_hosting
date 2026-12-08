from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from videos.models import Video, Category

User = get_user_model()


class VideoAppTests(TestCase):
    def setUp(self):
        # Создаем автора и зрителя
        self.author = User.objects.create_user(username='author', password='password123', role='author')
        self.viewer = User.objects.create_user(username='viewer', password='password123', role='viewer')
        self.category = Category.objects.create(name='Тест', slug='test')

        # Создаем тестовое видео
        self.video = Video.objects.create(
            title='Тестовое видео',
            description='Описание',
            author=self.author,
            category=self.category,
            status=Video.Status.PUBLISHED
        )

    def test_index_page(self):
        """Проверка доступности главной страницы"""
        response = self.client.get(reverse('videos:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Тестовое видео')

    def test_search(self):
        """Проверка поиска"""
        response = self.client.get(reverse('videos:index'), {'q': 'Тестовое'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Тестовое видео')

        response = self.client.get(reverse('videos:index'), {'q': 'Несуществующее'})
        self.assertNotContains(response, 'Тестовое видео')

    def test_video_detail(self):
        """Проверка страницы видео"""
        response = self.client.get(reverse('videos:detail', args=[self.video.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Тестовое видео')

        # Проверяем, что просмотр добавился
        self.video.refresh_from_db()
        self.assertEqual(self.video.views_count, 1)

    def test_like_toggle(self):
        """Проверка лайков"""
        self.client.login(username='viewer', password='password123')
        response = self.client.post(reverse('videos:toggle_like', args=[self.video.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {'liked': True, 'total_likes': 1})

        # Повторный клик должен убрать лайк
        response = self.client.post(reverse('videos:toggle_like', args=[self.video.pk]))
        self.assertJSONEqual(response.content, {'liked': False, 'total_likes': 0})