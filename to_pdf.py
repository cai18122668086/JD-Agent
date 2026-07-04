"""一键把生成的 HTML 简历转成 PDF。

优先用本机 Edge / Chrome 的无头打印（Chromium 内核，最忠实还原 CSS，
Windows 自带 Edge，无需额外安装任何库）。找不到浏览器时给出手动指引。

用法：
    python to_pdf.py                       # 默认转 output/优化简历.html
    python to_pdf.py 某个.html 输出.pdf    # 指定输入输出
"""
import os
import sys
import subprocess

DEFAULT_HTML = os.path.join("output", "优化简历.html")

# 常见的 Edge / Chrome 安装位置（Windows）
_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def _find_browser() -> str:
    for p in _CANDIDATES:
        if os.path.exists(p):
            return p
    return ""


def html_to_pdf(html_path: str, pdf_path: str) -> bool:
    if not os.path.exists(html_path):
        print(f"❌ 找不到 HTML：{html_path}，请先运行 python main.py 生成简历")
        return False

    browser = _find_browser()
    if not browser:
        print("⚠️ 没找到 Edge/Chrome，无法自动转换。请手动导出：")
        print(f"   1) 用浏览器打开 {html_path}")
        print("   2) Ctrl+P → 目标选“另存为 PDF”")
        print("   3) 边距选“无”，勾选“背景图形”，保存")
        return False

    html_abs = os.path.abspath(html_path)
    pdf_abs = os.path.abspath(pdf_path)
    # file:// 需要正斜杠
    file_url = "file:///" + html_abs.replace("\\", "/")
    cmd = [
        browser, "--headless", "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_abs}",
        file_url,
    ]
    print(f"用浏览器无头模式转换中……（{os.path.basename(browser)}）")
    try:
        subprocess.run(cmd, check=True, timeout=60,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:  # noqa: BLE001
        print(f"❌ 转换失败：{e}")
        print("   可改用手动方式：浏览器打开 HTML → Ctrl+P → 另存为 PDF（勾“背景图形”）")
        return False

    if os.path.exists(pdf_abs):
        print(f"✅ PDF 已生成：{pdf_path}")
        return True
    print("❌ 未生成 PDF，请改用手动方式（Ctrl+P → 另存为 PDF）")
    return False


def main():
    html_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_HTML
    if len(sys.argv) > 2:
        pdf_path = sys.argv[2]
    else:
        pdf_path = os.path.splitext(html_path)[0] + ".pdf"
    html_to_pdf(html_path, pdf_path)


if __name__ == "__main__":
    main()
