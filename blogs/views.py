from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm
from .models import BlogPost


def home(request):
    """公开首页：介绍作者，并按日期从新到旧列出所有文章。"""
    posts = BlogPost.objects.select_related("owner").order_by("-date_added", "-pk")
    return render(
        request,
        "blogs/home.html",
        {
            "author_name": settings.BLOG_AUTHOR_NAME,
            "author_intro": settings.BLOG_AUTHOR_INTRO,
            "posts": posts,
        },
    )


def post_detail(request, pk):
    """公开文章详情：找不到对应编号时返回 404。"""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)
    return render(request, "blogs/detail.html", {"post": post})


@login_required
def post_new(request):
    """新建文章：只有 POST 才写数据库，保存前把作者设为当前登录用户。"""
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            return redirect("blogs:detail", pk=post.pk)
    else:
        form = PostForm()
    return render(
        request,
        "blogs/post_form.html",
        {"form": form, "is_edit": False},
    )


@login_required
def post_edit(request, pk):
    """编辑文章：在处理表单之前先核对当前用户是不是文章作者。"""
    post = get_object_or_404(BlogPost, pk=pk)
    if post.owner != request.user:
        raise PermissionDenied("只有文章作者可以编辑这篇文章")

    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect("blogs:detail", pk=post.pk)
    else:
        form = PostForm(instance=post)
    return render(
        request,
        "blogs/post_form.html",
        {"form": form, "is_edit": True, "post": post},
    )
