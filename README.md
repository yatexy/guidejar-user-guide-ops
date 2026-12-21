# Guidejar User Guide Operations (`guidejar-user-guide-ops`)

一套专用于 **Guidejar 官网（`www.guidejar.com`）** 的全自动操作指南制作与质检 Agent Skill（适配 Workday ESS/MSS 及企业门户，内置 Obayashi / Rainbow Centre / 通用预设）。

发给 AI **「目标网站 URL + 要录的功能 + 客户名称」**，即可全自动完成：
1. 浏览器 `1280×800` 实录操作步骤、页面文案与点击热点百分比坐标；
2. 自动生成统一色号、规范大小写的 Stakeholder 角色封面卡（如 Obayashi `#009933`）；
3. 自动模糊真实隐私数据与 Workday 顶部黑色 `On behalf of:` 代理栏；
4. 编写标准英文步骤文案并通过 5 项团队规范确定性 QA 门禁；
5. 直接在 Guidejar 网页端建好指南、上传图片、拖放点击热点、关闭自动放大并将圆圈设为 `0.75x`，发布验收。

---

## 一键拉取安装（发给朋友直接运行）

根据你使用的 AI 工具，选择对应一条命令直接克隆到 Skills 目录即可自动生效：

### Antigravity (AGY)
```bash
git clone https://github.com/yatexy/guidejar-user-guide-ops.git ~/.gemini/config/skills/guidejar-user-guide-ops
```

### Codex / 通用 Agent
```bash
git clone https://github.com/yatexy/guidejar-user-guide-ops.git ~/.agents/skills/guidejar-user-guide-ops
```

### Cursor
```bash
git clone https://github.com/yatexy/guidejar-user-guide-ops.git ~/.cursor/skills/guidejar-user-guide-ops
```

### Claude Code
```bash
git clone https://github.com/yatexy/guidejar-user-guide-ops.git ~/.claude/skills/guidejar-user-guide-ops
```

### 后续更新
进入安装目录执行：
```bash
git pull
```

### 可选依赖
- `scripts/qa_audit.py`：**零第三方依赖**，系统自带 Python 3 即可直接运行。
- `scripts/generate_stakeholder_slide.py` & `scripts/mask_screenshots.py`：需安装 Pillow：
  ```bash
  pip install Pillow
  ```

---

## 日常派活示例

- **全自动制作新指南**：
  > 按 Obayashi 规范，在 `<目标网站 URL>` 上录一遍 `<功能名称>`，做好标准角色封面卡、隐私打码和英文文案，直接帮我在 Guidejar 网页端建好并把热点放好。
- **一键质检并修复已有指南**：
  > 按 Obayashi 规范质检这个 Guidejar 链接 `<Guidejar URL>`，查出缺句号、全大写角色名、色号不统一、多余 Description、漏打码（含顶部 `On behalf of:` 黑条）和 `🚀`，然后进编辑器帮我改好。

---

## 内置文件总览

| 文件 | 作用 |
| :--- | :--- |
| `SKILL.md` | 核心总控指令（6 阶段全自动新建流水线 + 已有指南质检修复流程） |
| `references/guidejar-ui-playbook.md` | 实测验证的 Guidejar 网页端操作手册（`Build It Yourself`、`Add Media`、`Add Hotspot`、`Customize guide` 不放大与 `0.75x` 圆圈、`Image Editor` Blur 40） |
| `references/qa-standards.md` | 5 项团队规范细则与 Workday 隐私漏打码排查表 |
| `references/copywriting-guide.md` | Workday / 企业门户标准英文句式模板与正反例 |
| `references/client-profiles.json` | 客户规则预设（`obayashi`、`rainbow-centre`、`default`，按需修改色号或新增客户） |
| `scripts/generate_stakeholder_slide.py` | 自动生成统一色号、强制 Title Case 的 `1280×800` Stakeholder 封面 PNG |
| `scripts/mask_screenshots.py` | 本地批量模糊打码（支持 `--blur-workday-topbar` 一键糊掉顶部黑条） |
| `scripts/qa_audit.py` | 零依赖 5 项规范自动质检与文案纠错脚本 |
