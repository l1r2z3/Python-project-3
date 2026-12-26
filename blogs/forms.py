from django import forms

from .models import BlogPost


class PostForm(forms.ModelForm):
    """只开放标题和正文两个字段；作者由服务器根据登录用户自动设置。"""

    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        labels = {
            "title": "标题",
            "text": "正文",
        }
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-input", "placeholder": "请输入文章标题"}
            ),
            "text": forms.Textarea(
                attrs={"class": "form-input", "rows": 12, "placeholder": "请输入文章正文"}
            ),
        }
