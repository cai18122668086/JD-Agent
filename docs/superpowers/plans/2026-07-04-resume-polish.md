# 简历美化增强计划（2026-07-04）

**目标：** 给 JD-Agent 补上「能复用、拿得出手」的最后一公里——加头像、精修模板还原你原简历风格、一键导出 PDF。**不改动 Agent 核心逻辑**（analyze/generate/evaluate/reflection_loop 全部不动）。

**设计原则：** 头像是「展示资源」而非「简历内容」，所以**不塞进 LLM 生成的数据结构**，由 renderer 单独接收一个本地图片路径——这样 generator/evaluator 的契约保持干净，Agent 逻辑零改动。

---

## 改动清单（6 个文件，其中 2 个新增）

### 1. `template.html`（改）—— 精修还原你原版风格
- 左栏顶部**新增圆角头像位** `{{avatar}}`（有图显示、无图自动留空）。
- 精修 CSS：头像圆角+细边框、贴合原版的间距/字号、◆ 标题装饰符保留。
- **新增打印友好样式**（关键，保证导出 PDF 不丢粉蓝背景）：
  - `body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }`
  - `@page { size: A4; margin: 0; }`
  - `.entry { break-inside: avoid; }`（避免一条经历被切到两页）

### 2. `renderer.py`（改）—— 支持头像内嵌
- `render(resume_struct, out_path, avatar_path=None)`：新增可选参数，**默认 None，向后兼容**（老测试不受影响）。
- 新增 `_avatar_block(avatar_path)`：图片存在 → 读成 bytes 做 **base64 内嵌**（`<img src="data:image/jpeg;base64,...">`，导出 PDF 不丢图）；不存在 → 返回空串。
- mapping 里加 `{{avatar}}`。

### 3. `main.py`（改）—— 自动带上头像
- 约定路径 `inputs/头像.jpg`（你的证件照我已复制到位）。
- `render(result["resume"], OUT_PATH, avatar_path=avatar if os.path.exists(avatar) else None)`。

### 4. `to_pdf.py`（新增）—— 一键 HTML→PDF，零额外安装
- 自动探测本机 **Edge / Chrome**，用 `--headless --print-to-pdf` 生成 PDF（Chromium 内核，还原 CSS 最准，且 Windows 自带 Edge、无需装任何东西）。
- 找不到浏览器时**优雅降级**：打印提示，引导用手动 Ctrl+P。
- 用法：`python to_pdf.py`（把 `output/优化简历.html` 转成 `output/优化简历.pdf`）。

### 5. `tests/test_renderer.py`（改）—— 加头像测试
- 保留原测试（验证向后兼容）。
- 新增：造一张假图片文件传给 `avatar_path`，断言输出里含 `data:image/jpeg;base64`。

### 6. `.gitignore`（改）—— 保护个人隐私 + 忽略临时件
- 加 `.preview/`（渲染预览图）、`inputs/头像.jpg`、`inputs/简历.*`、`inputs/jd.txt`、`output/*.pdf`——**你的照片和简历内容不进 git**。

### 7. `README.md`（改）
- 加「导出 PDF」小节：首选 `python to_pdf.py`，备选浏览器 Ctrl+P（记得勾「背景图形」）。

---

## 验证方式
1. `pytest -v` —— 全部通过（原 14 个 + 新增头像测试）。
2. 用现有 `output/优化简历.html` 重新渲染一版带头像的，**我渲染成图片贴给你看**效果。
3. 跑 `python to_pdf.py`，确认生成 PDF（若本机 Edge 可用）。

## 提交
- 一个 commit：`feat: 简历模板加头像 + 打印友好样式 + 一键导出PDF`。

## 不做的事（守住边界）
- 不抠你原 PDF 的位图背景（纯 CSS 还原更专业、更好改）。
- 不改 Agent 任何逻辑、不改 prompts、不改 LLM 数据结构。
