"""生成 README 用的【脱敏】演示简历截图 assets/demo.png。

关键点：这里用的是一份完全【虚构】的简历数据（假名/占位号码/无头像），
不碰任何真实个人信息、不调用任何 LLM——直接喂给 renderer.render 出 HTML，
再用本机无头 Edge/Chrome 截成 PNG。复用 to_pdf._find_browser，零新依赖。

用法：
    PYTHONIOENCODING=utf-8 PYTHONUTF8=1 python scripts/make_demo.py
"""
import os
import sys
import subprocess

# 让脚本能 import 到项目根目录的模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from renderer import render          # noqa: E402
from to_pdf import _find_browser     # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ============ 完全虚构的演示简历（无任何真实个人信息）============
DEMO_RESUME = {
    "name": "李明",
    "gender_age": "男 | 24岁",
    "contact": {
        "电话": "138-0000-0000",
        "微信": "demo_wx_id",
        "邮箱": "demo@example.com",
    },
    "job_intent": {
        "求职意向": "Python AI 算法实习生",
        "期望薪资": "面议",
        "期望城市": "深圳",
    },
    "certificates": ["计算机等级三级", "大学英语六级", "PMP（示例）"],
    "advantages": [
        "精通 Python：脚本开发、接口调用、自动化任务、数据处理",
        "LLM 应用：Prompt 工程、结构化输出、RAG 检索增强、Agent 编排",
        "AI 工具：熟悉 GPT / Claude 系列，能独立完成 API 集成",
        "工程能力：FastAPI 接口、Docker 容器化、pytest 单元测试",
    ],
    "work": [
        {
            "org": "某科技有限公司",
            "role": "AI 应用开发实习生",
            "date": "2025.06 - 2025.12",
            "bullets": [
                "参与内部 AI 工具链建设，把人工流程拆解为可配置的自动化任务",
                "基于 LLM API 实现文本分析与结构化抽取，准确率显著提升",
            ],
        },
    ],
    "projects": [
        {
            "name": "JD-Agent 简历智能优化 Agent",
            "role": "独立开发",
            "date": "2025.09 - 2025.11",
            "tech": "Python、LLM API、LangChain、FAISS、FastAPI、Docker",
            "bullets": [
                "读取 JD 与简历 → 分析匹配差距 → 生成优化简历 → 反思循环自评迭代",
                "RAG 检索增强问答：切块 → 向量化 → FAISS 检索 → 依据片段作答",
                "FastAPI 封装 HTTP 接口，Docker 容器化，30 个单元测试全绿",
            ],
        },
    ],
    "education": [
        {
            "school": "某某大学",
            "degree": "本科",
            "major": "计算机科学与技术",
            "date": "2021 - 2025",
            "bullets": [
                "主修：数据结构、算法、机器学习、数据库",
                "校级程序设计竞赛二等奖（示例）",
            ],
        },
    ],
}


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    html_path = os.path.join(ROOT, ".preview", "demo_public.html")
    os.makedirs(os.path.dirname(html_path), exist_ok=True)
    png_path = os.path.join(ROOT, "assets", "demo.png")

    # 1) 渲染 HTML（avatar_path=None → 不放任何真人照片）
    render(DEMO_RESUME, html_path, avatar_path=None)
    # 演示图专用：去掉模板固定的 min-height，让页面高度贴合内容（避免底部大片留白）；
    # 并让左右两栏等高（align-items:stretch 已是 flex 默认，去掉 min-height 后按较高的右栏撑开）。
    with open(html_path, encoding="utf-8") as f:
        doc = f.read()
    doc = doc.replace("min-height:1160px;", "").replace("min-height:1160px", "")
    # 收紧页面外边距，截图更贴合
    doc = doc.replace("background:#e9eef5; }",
                      "background:#e9eef5; padding:24px 0; }")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"[1/2] 脱敏 HTML 已生成：{html_path}")

    # 2) 无头浏览器截图成 PNG
    browser = _find_browser()
    if not browser:
        print("未找到 Edge/Chrome，无法自动截图。请手动用浏览器打开 HTML 截图。")
        sys.exit(1)

    file_url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    cmd = [
        browser, "--headless", "--disable-gpu",
        "--hide-scrollbars", "--force-device-scale-factor=2",
        "--window-size=1240,820",
        f"--screenshot={os.path.abspath(png_path)}",
        file_url,
    ]
    subprocess.run(cmd, check=True, timeout=60,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(png_path):
        print(f"[2/2] 演示截图已生成：{png_path}")
    else:
        print("截图失败，请检查浏览器路径。")
        sys.exit(1)


if __name__ == "__main__":
    main()
