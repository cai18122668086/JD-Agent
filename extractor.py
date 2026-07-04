"""统一文本提取：txt 直读，pdf 用 pdfplumber。简历与 JD 复用同一函数。"""
import os


def extract_text(path: str) -> str:
    if not os.path.exists(path):
        raise FileNotFoundError(f"文件不存在：{path}")
    ext = os.path.splitext(path)[1].lower()
    if ext == ".txt":
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    if ext == ".pdf":
        return _extract_pdf(path)
    raise ValueError(f"不支持的文件类型：{ext}（仅支持 .txt / .pdf）")


def _extract_pdf(path: str) -> str:
    import pdfplumber
    parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            if text:
                parts.append(text)
    result = "\n".join(parts).strip()
    if not result:
        raise ValueError(f"PDF 未提取到文字（可能是扫描件）：{path}，请改用 txt")
    return result
