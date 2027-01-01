# Google Antigravity 中文实战手册与开箱工具包（v2.43.x）

> **面向普通用户（零代码、非纯程序员）的第一部完整实战手册 ＋ 开箱即用离线工具与规则包**  
> **版本基准**：2027-01-01 真机逐屏实测校准 **`v2.43.1`**（覆盖原生简体中文、`Gemini Helium`、全员免费 `Remote Agents`、原生手机 App、三分区设置、`Workspace Trust`、本地表格/HTML 预览与 `/theme` 自定义主题）

很多教程把 Google Antigravity 当成纯代码编辑器来讲，让不懂编程的普通人望而却步。但从官网最新定位「面向编码与工作的 AI Agent 平台」就能看出来，它同样是普通人整理本地文件、做离线效率工具、定时生成周报、手机远程指挥电脑的桌面主力助手。

本仓库采用 **单仓持续维护**，当前已完整交付**第一部（普通人从 0 到 1 入门篇）**，后续**第二部（个人工作台起步包 ＋ 科研与深度写作进阶篇）**以及 Antigravity 后续版本更新都会直接合并进本仓库，欢迎先点个 **Star** 收藏防走丢。

---

## 仓库目录导航

```text
antigravity-guide-zh/
├── README.md                              # 你正在看的导航首页
├── ROADMAP.md                             # 更新计划与第二部《个人工作台与科研进阶篇》预告
├── guide/                                 # 完整 13 节中文图文实战手册（含全部高清配图）
│   ├── full-guide.md                      # 一页读完：完整全量版
│   ├── 01-getting-started.md              # 第 01–02 节：安装登录、官方中文、双避坑与 5 个顺手设置
│   ├── 02-hands-on-demos.md               # 第 03–04 节：2 个实用 Demo 全流程 ＋ 大香蕉 3 生图实操
│   ├── 03-models-quota-commands.md        # 第 05–09 节：模型选型、省额 3 经验、三档权限、斜杠命令与喂资料
│   ├── 04-daily-power-workflow.md         # 第 10–12 节：插件/规则/技能、Live 语音、Automations、手机 App 与云端
│   ├── 05-cheatsheet-faq.md               # 第 13 节：中英对照速查、排错 5 条与双份额度彩蛋
│   └── images/                            # 13 张高清配套图（官网实截、Demo 实渲、出版级速查图）
├── demos/                                 # 2 个明天就能真用的离线成品 ＋ 1 个定时周报轻演示
│   ├── 01-folder-organizer/               # 主 Demo 1：杂乱文件夹自动归类 ＋ 单文件离线报销/资料看板
│   ├── 02-2027-goal-tracker/              # 主 Demo 2：2027 个人目标与每周习惯复盘面板（浅/深双版＋大香蕉 3 配图）
│   └── 03-weekly-report-automation/       # 轻演示：Automations 每周五自动扫描工作目录生成一页周报草稿
└── starter-kit/                           # 3 分钟抄作业开箱装备包
    ├── GEMINI.md                          # 普通人清爽安全版全局规则（简体中文、不删原文件、不毁白名单）
    ├── prompts/                           # 5 套高频日常可直接复制提示词
    └── cheatsheet/                        # v2.43 中英速查与新手排错 6 条
```

---

## 1 分钟快速上手（抄作业三步走）

1. **先装好清爽全局规则**：把 [`starter-kit/GEMINI.md`](starter-kit/GEMINI.md) 复制到 `~/.gemini/GEMINI.md`（Windows 为 `%USERPROFILE%\.gemini\GEMINI.md`），立刻锁定简体中文回复、不删原始文件、改前先给计划；
2. **双击体验两个真正能用的离线成品**：
   - 双击 [`demos/01-folder-organizer/dashboard.html`](demos/01-folder-organizer/dashboard.html)：看 14 份杂乱票据与文档一键整理后的本地搜索与金额汇总看板（可一键导出 CSV，改个路径就能理自己的下载目录）；
   - 双击 [`demos/02-2027-goal-tracker/index.html`](demos/02-2027-goal-tracker/index.html)（以及深色 Fork 分叉版 [`index-dark-fork.html`](demos/02-2027-goal-tracker/index-dark-fork.html)）：零注册、离线 `localStorage` 自动保存、带 12 周打卡热力图和 Markdown 周报导出，清空示例即可陪伴你一整年；
3. **按需查阅完整手册与速查卡**：通读 [`guide/full-guide.md`](guide/full-guide.md)，英文按钮拿不准时直接翻 [`starter-kit/cheatsheet/ui-en-zh-v243.md`](starter-kit/cheatsheet/ui-en-zh-v243.md)。

---

## 版本更新记录

- **`2027-01-01`（v1.0 正式发布 · 中文真机逐屏核验版）**：
  - 对齐 Google Antigravity **`v2.43.1`** 官方中文稳定版，逐屏核验全量设置、四级终端命令权限路径、模型菜单与斜杠命令；
  - 完成第一部 13 节完整手册、13 张高清图、2 个离线可用主 Demo、1 个 `自动化（Automations）` 轻演示与全套 `starter-kit`；
  - 预告第二部个人工作台 Skill / 插件与科研深度写作进阶篇（详见 [`ROADMAP.md`](ROADMAP.md)）。

## 许可协议

本仓库全部文档、规则模板与示例源码基于 [MIT License](LICENSE) 开源，欢迎自由自用、改编与二次分享。
