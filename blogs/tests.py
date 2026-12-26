from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost

User = get_user_model()


class BlogPermissionTests(TestCase):
    def setUp(self):
        self.lrz = User.objects.create_user(username="author_user", password="testpass123")
        self.kai = User.objects.create_user(username="other_user", password="testpass123")
        self.post = BlogPost.objects.create(
            title="原始标题",
            text="原始正文",
            owner=self.lrz,
        )

    def test_guest_can_read_home_and_detail(self):
        home = self.client.get(reverse("blogs:home"))
        self.assertEqual(home.status_code, 200)
        self.assertContains(home, "原始标题")
        detail = self.client.get(reverse("blogs:detail", args=[self.post.pk]))
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, "原始正文")

    def test_detail_returns_404_when_post_missing(self):
        response = self.client.get(reverse("blogs:detail", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_guest_is_redirected_to_login_for_new_and_edit(self):
        new_response = self.client.get(reverse("blogs:new"))
        self.assertEqual(new_response.status_code, 302)
        self.assertIn("/accounts/login/", new_response["Location"])

        edit_response = self.client.get(reverse("blogs:edit", args=[self.post.pk]))
        self.assertEqual(edit_response.status_code, 302)
        self.assertIn("/accounts/login/", edit_response["Location"])

    def test_author_can_edit_and_post_count_unchanged(self):
        self.client.force_login(self.lrz)
        response = self.client.post(
            reverse("blogs:edit", args=[self.post.pk]),
            {"title": "改后的标题", "text": "改后的正文"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("blogs:detail", args=[self.post.pk]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "改后的标题")
        self.assertEqual(self.post.text, "改后的正文")
        self.assertEqual(BlogPost.objects.filter(owner=self.lrz).count(), 1)

    def test_other_user_cannot_edit(self):
        self.client.force_login(self.kai)
        get_response = self.client.get(reverse("blogs:edit", args=[self.post.pk]))
        self.assertEqual(get_response.status_code, 403)

        post_response = self.client.post(
            reverse("blogs:edit", args=[self.post.pk]),
            {"title": "被拒绝的标题", "text": "被拒绝的正文"},
        )
        self.assertEqual(post_response.status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "原始标题")

    def test_new_post_sets_owner_to_current_user(self):
        self.client.force_login(self.lrz)
        response = self.client.post(
            reverse("blogs:new"),
            {"title": "新文章", "text": "新文章正文"},
        )
        self.assertEqual(response.status_code, 302)
        created = BlogPost.objects.get(title="新文章")
        self.assertEqual(created.owner, self.lrz)
        self.assertEqual(BlogPost.objects.filter(owner=self.lrz).count(), 2)
