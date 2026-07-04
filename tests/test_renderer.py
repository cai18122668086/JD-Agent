from renderer import render


def test_render_writes_html(tmp_path):
    struct = {
        "name": "测试", "gender_age": "女 | 21岁",
        "contact": {"电话": "123", "微信": "wx", "邮箱": "a@b.com"},
        "job_intent": {"求职意向": "Python", "期望薪资": "2-4K", "期望城市": "广州"},
        "certificates": ["计算机三级"],
        "advantages": ["精通 Python"],
        "work": [{"org": "公司", "role": "实习", "date": "2025", "bullets": ["做了A"]}],
        "projects": [{"name": "项目", "role": "负责人", "date": "2025", "tech": "Python", "bullets": ["实现B"]}],
        "education": [{"school": "学校", "degree": "本科", "major": "通信", "date": "2023-2027", "bullets": ["社团"]}],
    }
    out = tmp_path / "r.html"
    render(struct, str(out))
    html = out.read_text(encoding="utf-8")
    assert "测试" in html and "精通 Python" in html and "项目" in html


def _struct():
    return {
        "name": "测试", "gender_age": "女 | 21岁",
        "contact": {"电话": "123"}, "job_intent": {"求职意向": "Python"},
        "certificates": [], "advantages": [], "work": [], "projects": [], "education": [],
    }


def test_render_without_avatar_has_no_img(tmp_path):
    out = tmp_path / "r.html"
    render(_struct(), str(out))
    html = out.read_text(encoding="utf-8")
    assert "data:image" not in html  # 没传头像时不应内嵌任何图片
    assert "<img" not in html


def test_render_with_avatar_embeds_base64(tmp_path):
    # 造一个假的图片文件（内容是不是真图片不影响 base64 内嵌逻辑）
    img = tmp_path / "头像.jpg"
    img.write_bytes(b"\xff\xd8\xff\xe0FAKEJPEG")
    out = tmp_path / "r.html"
    render(_struct(), str(out), avatar_path=str(img))
    html = out.read_text(encoding="utf-8")
    assert "data:image/jpeg;base64," in html
    assert "avatar-wrap" in html
