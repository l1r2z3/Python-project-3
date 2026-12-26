from django.contrib.auth.hashers import make_password
from django.db import migrations


INITIAL_POSTS = [
    (
        "为什么选择 Django 做个人博客",
        "Django 把网址分发、数据库访问、模板渲染和登录系统都打包好了，"
        "我们只需要按规则写模型、视图和模板，就能搭起一个真正能读能写的动态网站。\n\n"
        "访问首页时，浏览器发出 GET / 请求；Django 查询数据库里的文章，"
        "把数据填进 HTML 模板，再把生成的页面发回浏览器。这就是本项目最核心的一条主线。",
    ),
    (
        "一次编辑请求里看到的 200、302 和 403",
        "打开编辑页时是 GET，返回 200 并带上原来的标题和正文；"
        "点击保存后是 POST，服务器核对登录状态和作者身份，更新同一篇文章，"
        "再返回 302 跳转到详情页；如果换一个账号尝试编辑别人的文章，服务器会返回 403 拒绝修改。\n\n"
        "登录只说明「你是谁」，作者校验才决定「你能不能改这一篇」。",
    ),
]


def create_initial_data(apps, schema_editor):
    User = apps.get_model("auth", "User")
    BlogPost = apps.get_model("blogs", "BlogPost")

    lrz, _ = User.objects.get_or_create(
        username="lrz",
        defaults={
            "password": make_password("lrz123456"),
            "is_staff": True,
            "is_superuser": True,
            "email": "lrz@example.com",
        },
    )
    User.objects.get_or_create(
        username="kai",
        defaults={
            "password": make_password("kai123456"),
            "email": "kai@example.com",
        },
    )

    for title, text in INITIAL_POSTS:
        BlogPost.objects.get_or_create(
            title=title,
            defaults={"text": text, "owner": lrz},
        )


def noop_reverse(apps, schema_editor):
    # 撤销迁移时不删除用户数据，避免误删后续在后台新建的文章。
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("blogs", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_initial_data, noop_reverse),
    ]
