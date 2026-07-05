"""生成 README 用的架构图 assets/architecture.png。

自包含 HTML + 内联 CSS 画一张精美的架构/数据流图，再用本机无头 Edge/Chrome
截成 PNG。与简历同色系（粉蓝渐变），零新依赖。

用法：
    PYTHONIOENCODING=utf-8 PYTHONUTF8=1 python scripts/make_arch.py
"""
import os
import sys
import subprocess

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from to_pdf import _find_browser  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
  body { font-family:"Microsoft YaHei","PingFang SC",sans-serif;
         background:linear-gradient(135deg,#fdf1f4,#eef4fb); padding:44px 48px 30px; color:#2a2a2a; }
  .wrap { width:1180px; margin:0 auto; }
  h1 { font-size:26px; font-weight:800; color:#1a1a1a; letter-spacing:1px; }
  h1 .sub { font-size:15px; font-weight:600; color:#5b8def; margin-left:12px; }
  .desc { font-size:13.5px; color:#666; margin:8px 0 26px; }

  .layer { border-radius:16px; padding:20px 22px 22px; margin-bottom:20px;
           box-shadow:0 4px 20px rgba(80,100,160,.10); }
  .layer-title { font-size:15px; font-weight:800; margin-bottom:16px; display:flex; align-items:center; gap:8px; }
  .layer-title .tag { font-size:11.5px; font-weight:600; color:#fff; padding:2px 10px; border-radius:20px; }

  .core { background:rgba(255,255,255,.62); border:1.5px solid rgba(91,141,239,.28); }
  .core .layer-title { color:#3a5bbf; } .core .tag { background:#5b8def; }
  .rag  { background:rgba(252,230,236,.55); border:1.5px solid rgba(224,122,158,.30); }
  .rag  .layer-title { color:#c2557f; } .rag .tag { background:#e07a9e; }
  .infra{ background:rgba(234,240,250,.66); border:1.5px solid rgba(120,150,200,.28); }
  .infra .layer-title { color:#4a6aa8; } .infra .tag { background:#7b95c8; }

  .flow { display:flex; align-items:stretch; gap:0; flex-wrap:nowrap; }
  .box { background:#fff; border-radius:12px; padding:13px 16px; font-size:13.5px; font-weight:700;
         box-shadow:0 2px 8px rgba(0,0,0,.07); text-align:center; display:flex; flex-direction:column;
         justify-content:center; min-width:118px; }
  .box .s { font-size:11.5px; font-weight:500; color:#888; margin-top:4px; line-height:1.5; }
  .arrow { display:flex; align-items:center; color:#5b8def; font-size:20px; font-weight:800; padding:0 10px; }

  /* 反思循环高亮块 */
  .loop { position:relative; background:linear-gradient(135deg,#eef3ff,#f7ecff);
          border:1.6px solid rgba(91,141,239,.45); border-radius:14px; padding:16px 18px 18px; flex:1; }
  .loop-tag { position:absolute; top:-11px; left:16px; background:#5b8def; color:#fff;
              font-size:11.5px; font-weight:700; padding:2px 12px; border-radius:20px; }
  .loop-inner { display:flex; align-items:center; gap:0; margin-top:4px; }
  .loop .box { background:#fff; min-width:104px; }
  .loop-back { font-size:12px; color:#e07a9e; font-weight:700; margin-top:12px; text-align:center;
               border-top:1px dashed rgba(224,122,158,.5); padding-top:9px; }

  .cols { display:flex; gap:18px; }
  .cols .layer { flex:1; margin-bottom:0; }
  .endpoints { display:flex; gap:10px; margin-top:2px; }
  .ep { background:#fff; border-radius:9px; padding:9px 12px; font-size:12.5px; font-weight:700;
        box-shadow:0 2px 7px rgba(0,0,0,.06); flex:1; text-align:center; }
  .ep .m { display:inline-block; font-size:10.5px; color:#fff; background:#7b95c8; border-radius:5px;
           padding:1px 7px; margin-right:5px; font-weight:700; }
  .foot { font-size:12px; color:#999; margin-top:18px; text-align:center; }
</style>
</head>
<body>
<div class="wrap">
  <h1>JD-Agent<span class="sub">中文简历智能优化 Agent · 系统架构</span></h1>
  <div class="desc">读 JD 与简历 → 分析匹配差距 → 反思循环自评迭代 → 渲染精美简历；并叠加 FastAPI 接口、RAG 检索问答、Docker 容器化。</div>

  <!-- 核心 Agent 流程 -->
  <div class="layer core">
    <div class="layer-title"><span class="tag">核心 Agent</span>命令行主流程（反思循环 Reflexion）</div>
    <div class="flow">
      <div class="box">输入<div class="s">JD / 简历<br>txt · pdf</div></div>
      <div class="arrow">→</div>
      <div class="box">分析<div class="s">评分 · 差距<br>建议</div></div>
      <div class="arrow">→</div>
      <div class="loop">
        <div class="loop-tag">↻ 反思循环（阈值 85 · 最多 3 轮）</div>
        <div class="loop-inner">
          <div class="box">生成<div class="s">优化简历结构</div></div>
          <div class="arrow">→</div>
          <div class="box">自评<div class="s">对照 JD 打分</div></div>
        </div>
        <div class="loop-back">◄ 不达标：带反馈自主再改一轮</div>
      </div>
      <div class="arrow">→</div>
      <div class="box">渲染<div class="s">双栏 HTML<br>一键转 PDF</div></div>
    </div>
  </div>

  <!-- 服务层 + RAG 层 并排 -->
  <div class="cols">
    <div class="layer infra">
      <div class="layer-title"><span class="tag">接口层</span>FastAPI HTTP 服务</div>
      <div class="endpoints">
        <div class="ep"><span class="m">GET</span>/health</div>
        <div class="ep"><span class="m">POST</span>/optimize</div>
        <div class="ep"><span class="m">POST</span>/ask</div>
      </div>
    </div>
    <div class="layer rag">
      <div class="layer-title"><span class="tag">RAG 检索</span>检索增强问答（/ask）</div>
      <div class="flow" style="justify-content:space-between;">
        <div class="box" style="min-width:88px;">切块<div class="s">中文标点</div></div>
        <div class="arrow">→</div>
        <div class="box" style="min-width:96px;">向量化<div class="s">bge-m3</div></div>
        <div class="arrow">→</div>
        <div class="box" style="min-width:88px;">FAISS<div class="s">top-k 检索</div></div>
        <div class="arrow">→</div>
        <div class="box" style="min-width:96px;">生成<div class="s">依据片段答</div></div>
      </div>
    </div>
  </div>

  <!-- 容器层 -->
  <div class="layer infra" style="margin-top:20px;">
    <div class="layer-title"><span class="tag">部署</span>Docker 容器化</div>
    <div class="flow">
      <div class="box" style="min-width:150px;">python:3.10-slim<div class="s">阿里云镜像装依赖</div></div>
      <div class="arrow">→</div>
      <div class="box" style="min-width:150px;">uvicorn api:app<div class="s">EXPOSE 8000</div></div>
      <div class="arrow">→</div>
      <div class="box" style="min-width:200px;">--env-file .env 注入密钥<div class="s">.env 不进镜像，可安全分发</div></div>
    </div>
  </div>

  <div class="foot">litellm · json-repair · LangChain · FAISS · FastAPI · Pydantic · Docker　|　30 个单元测试全绿</div>
</div>
</body>
</html>"""


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    html_path = os.path.join(ROOT, ".preview", "architecture.html")
    os.makedirs(os.path.dirname(html_path), exist_ok=True)
    png_path = os.path.join(ROOT, "assets", "architecture.png")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML)
    print(f"[1/2] 架构图 HTML 已生成：{html_path}")

    browser = _find_browser()
    if not browser:
        print("未找到 Edge/Chrome，无法自动截图。")
        sys.exit(1)

    file_url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    cmd = [
        browser, "--headless", "--disable-gpu",
        "--hide-scrollbars", "--force-device-scale-factor=2",
        "--window-size=1300,858",
        f"--screenshot={os.path.abspath(png_path)}",
        file_url,
    ]
    subprocess.run(cmd, check=True, timeout=60,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(png_path):
        print(f"[2/2] 架构图已生成：{png_path}")
    else:
        print("截图失败。")
        sys.exit(1)


if __name__ == "__main__":
    main()
