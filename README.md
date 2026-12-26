# Django 个人博客（项目三 · Web 开发）

一个基于 Django 5.2 的个人博客：游客可阅读全部文章，登录后可新建文章，只有文章作者本人可以编辑自己的文章。

## 一、本地运行

要求：Python 3.10+（已测试 Python 3.13 / Django 5.2.20）。

在项目根目录执行（PowerShell）：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

然后浏览器打开 <http://127.0.0.1:8000/>。

如果激活虚拟环境时提示禁止运行脚本，先执行：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

> 说明：`.gitignore` 排除了 `db.sqlite3`，所以克隆仓库后执行 `migrate` 会自动运行 `blogs/migrations/0002_initial_data.py`，创建两个测试账号和两篇初始文章。

## 二、测试账号

| 用户名 | 密码 | 身份 | 用途 |
|---|---|---|---|
| `lrz` | `lrz123456` | 超级用户（可登录 `/admin/`） | 博客作者，可发布与编辑自己的文章 |
| `kai` | `kai123456` | 普通用户 | 用于演示「非作者编辑被拒绝（403）」 |

也可以在 Django 后台 `/admin/` 中自行创建用户和文章，或在终端执行 `python manage.py createsuperuser` 新建超级用户。

## 三、页面与网址

| 网址 | 功能 | 谁可以访问 |
|---|---|---|
| `/` | 首页：作者自我介绍 + 按日期倒序的文章列表 | 所有人 |
| `/posts/<pk>/` | 文章详情页 | 所有人 |
| `/accounts/login/` | 登录页 | 所有人 |
| `/accounts/logout/` | 退出（需 POST） | 已登录用户 |
| `/posts/new/` | 新建文章表单 | 已登录用户 |
| `/posts/<pk>/edit/` | 编辑文章表单 | 该文章作者 |
| `/admin/` | Django 后台管理文章与用户 | 超级用户 |

## 四、权限规则

| 访问者 | 操作 | 结果 |
|---|---|---|
| 游客 | 浏览首页、阅读文章 | 200 允许 |
| 游客 | 新建或编辑文章 | 302 跳转登录页 |
| lrz（作者） | 编辑自己的文章 | 200 表单 / 302 保存后跳转详情页 |
| Kai（非作者） | 编辑 lrz 的文章 | 403 Forbidden，数据库不变 |

核心校验位于 `blogs/views.py` 的 `post_edit`：

```python
@login_required
def post_edit(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    if post.owner != request.user:
        raise PermissionDenied("只有文章作者可以编辑这篇文章")
    ...
```

## 五、项目结构

```text
Blog/                     Django 项目配置
  settings.py             全局设置（应用、数据库、模板、作者信息、登录跳转）
  urls.py                 总网址表（admin / accounts / blogs）
blogs/                    博客应用
  models.py               BlogPost 模型：title, text, date_added, owner
  forms.py                PostForm（只开放 title 和 text）
  views.py                home / post_detail / post_new / post_edit
  urls.py                 博客网址表（app_name = "blogs"）
  admin.py                后台注册 BlogPost
  migrations/             0001 建表；0002 初始用户与两篇文章
  tests.py                6 项权限与表单测试
templates/
  base.html               公共骨架：导航、登录状态、页脚
  blogs/home.html         首页与文章列表
  blogs/detail.html       文章详情
  blogs/post_form.html    新增与编辑共用的表单
  registration/login.html 登录页
  403.html                403 页面（DEBUG=False 时生效）
static/css/style.css      样式
requirements.txt          依赖清单
```

## 六、运行测试

```powershell
python manage.py test
```

测试覆盖：游客可读、404、游客跳转登录、作者编辑更新同一篇、非作者 403、新增自动设置 owner。


git init
git add .
git commit -m "Django personal blog project 3"
git branch -M main
git remote add origin <https://github.com/repos>
git push -u origin main

