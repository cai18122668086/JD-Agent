"""命令行入口：读取 inputs/ 下的 JD 与简历 → 跑 agent → 打印分析 + 生成 HTML。"""
import json
import os

from extractor import extract_text
from agent import run_agent
from renderer import render

JD_PATH = os.path.join("inputs", "jd.txt")
RESUME_PATH = os.path.join("inputs", "简历.pdf")  # 也可换成 简历.txt
AVATAR_PATH = os.path.join("inputs", "头像.jpg")  # 可选：放了就自动嵌入简历
OUT_PATH = os.path.join("output", "优化简历.html")


def main():
    print("读取输入……")
    jd = extract_text(JD_PATH)
    resume = extract_text(RESUME_PATH if os.path.exists(RESUME_PATH)
                          else os.path.join("inputs", "简历.txt"))

    print("Agent 运行中（分析 → 反思循环生成）……")
    result = run_agent(jd, resume)

    print("\n===== 分析结果 =====")
    print(json.dumps(result["analysis"], ensure_ascii=False, indent=2))
    print(f"\n最终匹配度：{result['final_score']}")

    avatar = AVATAR_PATH if os.path.exists(AVATAR_PATH) else None
    render(result["resume"], OUT_PATH, avatar_path=avatar)
    print(f"\n✅ 优化简历已生成：{OUT_PATH}（双击用浏览器打开，可另存为 PDF）")
    print("   一键转 PDF：python to_pdf.py")


if __name__ == "__main__":
    main()
