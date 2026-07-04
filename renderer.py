"""把简历结构渲染成 HTML。纯字符串拼接，不依赖模板引擎，便于讲解。"""
import os
import base64
import html as _html


def _esc(s) -> str:
    return _html.escape(str(s))


def _avatar_block(avatar_path) -> str:
    """把本地头像图片读成 base64 内嵌进 HTML。
    内嵌而非外链：这样导出 PDF/换电脑打开都不丢图。图片不存在则返回空串（无头像照样渲染）。"""
    if not avatar_path or not os.path.exists(avatar_path):
        return ""
    ext = os.path.splitext(avatar_path)[1].lower().lstrip(".") or "jpeg"
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    with open(avatar_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f'<div class="avatar-wrap"><img src="data:image/{mime};base64,{b64}" alt="头像"></div>'


def _list_items(items) -> str:
    return "".join(f"<li>{_esc(x)}</li>" for x in items)


def _contact_block(contact: dict) -> str:
    return "".join(f"<p>{_esc(k)}：{_esc(v)}</p>" for k, v in contact.items() if v)


def _work_block(items) -> str:
    out = []
    for w in items:
        out.append(
            f'<div class="entry"><div class="entry-head">'
            f'<span class="entry-title">{_esc(w.get("org",""))}'
            f' <span class="entry-role">{_esc(w.get("role",""))}</span></span>'
            f'<span class="entry-date">{_esc(w.get("date",""))}</span></div>'
            f'<ul>{_list_items(w.get("bullets", []))}</ul></div>')
    return "".join(out)


def _proj_block(items) -> str:
    out = []
    for p in items:
        tech = f'<p class="tech">技术栈：{_esc(p.get("tech",""))}</p>' if p.get("tech") else ""
        out.append(
            f'<div class="entry"><div class="entry-head">'
            f'<span class="entry-title">{_esc(p.get("name",""))}'
            f' <span class="entry-role">{_esc(p.get("role",""))}</span></span>'
            f'<span class="entry-date">{_esc(p.get("date",""))}</span></div>'
            f'{tech}<ul>{_list_items(p.get("bullets", []))}</ul></div>')
    return "".join(out)


def _edu_block(items) -> str:
    out = []
    for e in items:
        out.append(
            f'<div class="entry"><div class="entry-head">'
            f'<span class="entry-title">{_esc(e.get("school",""))}'
            f' <span class="entry-role">{_esc(e.get("degree",""))} {_esc(e.get("major",""))}</span></span>'
            f'<span class="entry-date">{_esc(e.get("date",""))}</span></div>'
            f'<ul>{_list_items(e.get("bullets", []))}</ul></div>')
    return "".join(out)


def render(resume_struct: dict, out_path: str, avatar_path: str = None) -> None:
    tpl_path = os.path.join(os.path.dirname(__file__), "template.html")
    with open(tpl_path, encoding="utf-8") as f:
        tpl = f.read()
    ji = resume_struct.get("job_intent", {})
    mapping = {
        "{{avatar}}": _avatar_block(avatar_path),
        "{{name}}": _esc(resume_struct.get("name", "")),
        "{{gender_age}}": _esc(resume_struct.get("gender_age", "")),
        "{{contact}}": _contact_block(resume_struct.get("contact", {})),
        "{{job_intent}}": _contact_block(ji),
        "{{certificates}}": _list_items(resume_struct.get("certificates", [])),
        "{{advantages}}": _list_items(resume_struct.get("advantages", [])),
        "{{work}}": _work_block(resume_struct.get("work", [])),
        "{{projects}}": _proj_block(resume_struct.get("projects", [])),
        "{{education}}": _edu_block(resume_struct.get("education", [])),
    }
    for k, v in mapping.items():
        tpl = tpl.replace(k, v)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(tpl)
