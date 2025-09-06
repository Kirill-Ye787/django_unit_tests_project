from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from posts.models import Post

User = get_user_model()

class PostsViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username="author", password="pass1234")
        cls.posts = []
        for i in range(1, 6):
            cls.posts.append(Post.objects.create(title=f"Post {i}", body=f"Body {i}", author=cls.author))
        cls.first = cls.posts[0]
        cls.client = Client()

    def test_list_status_and_content(self):
        url = reverse('posts:list')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Post 1")

    def test_detail_ok_and_404(self):
        ok = reverse('posts:detail', kwargs={'pk': self.first.pk})
        resp_ok = self.client.get(ok)
        self.assertEqual(resp_ok.status_code, 200)
        bad = reverse('posts:detail', kwargs={'pk': 999999})
        resp_bad = self.client.get(bad)
        self.assertEqual(resp_bad.status_code, 404)

    def test_create_requires_login(self):
        url = reverse('posts:create')
        resp = self.client.get(url)
        self.assertIn(resp.status_code, (302, 401))

    def test_create_success(self):
        self.client.login(username="author", password="pass1234")
        url = reverse('posts:create')
        resp = self.client.post(url, data={'title':'New Post from test','body':'Hello'}, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Post.objects.filter(title='New Post from test').exists())

    def test_update_permissions(self):
        url = reverse('posts:update', kwargs={'pk': self.first.pk})
        # guest
        resp_guest = self.client.get(url)
        self.assertIn(resp_guest.status_code, (302, 403))
        # stranger
        stranger = User.objects.create_user(username="stranger", password="pass1234")
        self.client.login(username="stranger", password="pass1234")
        resp_stranger = self.client.get(url)
        self.assertIn(resp_stranger.status_code, (404, 403, 302))
        # author
        self.client.login(username="author", password="pass1234")
        resp_author = self.client.get(url)
        self.assertIn(resp_author.status_code, (200, 302))

    def test_api_returns_json(self):
        url = reverse('posts:api-list')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("application/json", resp.headers.get("Content-Type",""))
