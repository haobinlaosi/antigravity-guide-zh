# Antigravity v2.43.1 高频界面中英对照速查表

> 基准版本：2026-12-29 官方稳定版 `v2.43.1`（已适配 `v2.42` 新三分区设置结构）。
> 小技巧：在客户端里随时按 **`⌥⌘,`**（Windows 按 **`Ctrl+Alt+,`**），不用进设置页也能直接搜索任何设置项。

## 一、侧边栏与对话区

| 英文界面文字 | 中文意思 | 在哪里找 |
| :--- | :--- | :--- |
| `New Conversation` | 新建对话（`⌘N`） | 左侧栏顶部 |
| `Automations` | **自动化**（右上角 `+ 新建` 或 `使用提示词创建`） | 左侧栏 |
| `Plugins` / `Marketplace` / `Installed` | **插件**（右上角切换 `插件市场` / `已安装`） | 左侧栏 |
| `Projects` | **项目**（对应电脑里的一个文件夹） | 左侧栏 |
| `Conversations` | **对话**（未关联项目的零散对话） | 左侧栏 |
| `This Computer` / `Remote` | **此计算机** / **远程**（谷歌云端虚拟机） | 输入框上方 |
| `Local Checkout` / `New Worktree` | **本地检出**（直接改当前目录）/ 新建 Git 工作树副本 | 输入框上方（软件工程） |
| `Add Context`（`+` 号） | **添加上下文**（文件 / 文件夹 / 提及 / 操作 / 浏览器 / Drive） | 输入框左下角 |
| `Review` | 逐行查看文件改动，并可划行留言修改 | 对话与概览（软件工程） |
| `Fork Conversation` | **Fork 对话**（`在当前文件夹中 Fork` / 新工作树中 Fork） | AI 回复下方 |
| `Quote`（快捷键 `⌘L` / `Ctrl+L`） | 引用选中的某段回复或文档继续追问 | 划选文字菜单 |
| `Overview` / `Side Panel` | **概览**面板 / **侧边栏** | 窗口右上角 |

## 二、新版三分区设置（`Settings`，快捷键 `⌘,`）

| 所属分区 | 英文设置项 | 中文意思与建议 |
| :--- | :--- | :--- |
| `偏好设置 → 常规 (General)` | `Interface Layout` | **界面布局**：`知识工作` 精简布局（隐藏对话步骤、Review、终端与自定义 MCP，后台仍生效）vs `软件工程` 完整布局 |
| `偏好设置 → 常规 (General)` | `Queued messages` | **排队消息**：`排队`（等当前轮结束再发）vs `立即发送`（当前工具调完立刻插队） |
| `偏好设置 → 常规 (General)` | `Prevent sleep` / `Keep in menu bar` | **防止休眠** / **保留在菜单栏中**：跑长任务不断线，关窗后后台待命、菜单栏秒唤 |
| `偏好设置 → 外观 (Appearance)` | `Language` / `Preset` | **语言**（支持简体中文等 30 种语言）/ **深色主题预设**（配合 `/theme`） |
| `偏好设置 → 外观 (Appearance)` | `Conversation steps` | **对话步骤**（`默认` / `详细`）：**仅在「软件工程」完整布局下显示**，「知识工作」下自动隐藏 |
| `偏好设置 → 外观 → 高级设置` | `Conversation width` / `Context and quota indicator` | **对话宽度**（`窄 / 默认 / 宽 / 填充`）与 **上下文和配额指示器**（发送按钮旁进度圆环） |
| `偏好设置 → 语音 (Voice)` | `Voice mode` | **语音模式**：音色（Gemini Live）、麦克风与音量 |
| `偏好设置 → 通知 (Notifications)` | `Enable notifications / sounds` | **启用智能体通知** / **启用智能体提示音**：后台长任务完成或待审批时第一时间提醒 |
| `智能体 → 模型 (Models)` | `Orchestrator / API Keys` | **Orchestrator 设置**（规划模型 + 执行器模型）与个人 **Gemini API 密钥** |
| `智能体 → 用量 (Usage)` | `Weekly / Five Hour Limit` | 查看方案、**Gemini 模型** 与 **Claude 和 GPT 模型** 的每周 / 5 小时剩余限额与 **启用 AI 点数超额使用** |
| `智能体 → 权限 (Permissions)` | `This Computer / Remote` & `Tool permissions` | **此计算机** / **远程** 三档权限（**请求审查 / 自动 / 极速**）；点开 `高级 → 工具权限 → 终端命令` 可点 `添加` 设 `允许 / 拒绝` 规则 |
| `智能体 → 浏览器 (Browser)` | `Built-in Browser / Browser Subagent` | **链接打开方式**（外部/内置）、**下载位置**、**浏览数据** 与 **浏览器操作规则**（URL 允许/拒绝） |
| `系统 → 运行环境 (Environments)` | `Enable Remote Control` | **启用远程控制**、设置 **设备名称**、扫码配对或复制链接 |
| `左下角个人头像 (Account)` | `Hide name and email` | **隐藏姓名和邮箱**（位于「账号」页）：截图/录屏时隐藏姓名、邮箱与头像 |

## 三、权限、审批与常见弹窗提示

| 英文提示语 | 中文意思 | 正确做法 |
| :--- | :--- | :--- |
| `Further action required` | 登录需要补充身份/年龄验证 | **先点 `Verify` 验证，再回电脑点 `Sign in again`**（顺序别反） |
| `Workspace Trust` / `Restricted Mode` | `v2.43` 文件夹信任保护（受限模式） | 确认是自己安全的文件夹后，点击信任解锁完整能力 |
| `Request Review` / `Auto` / `Turbo` | **请求审查 / 自动 / 极速**（敏感先问 / 安全自动放行 / 关沙箱全放行） | 新手 `请求审查`，日常主力 **`自动`**，慎开 `极速` |
| `Needs attention` / `Approve` / `Deny` | 智能体暂停等你审批 / 批准 / 拒绝 | AI 久不动先看右侧栏是否有此提示 |
| `Stop` | 叫停内置浏览器控制 | 浏览器卡死或需亲自输密码时点它接管 |
| `Preview` / `Raw` | `v2.43` 本地表格与 HTML 预览 / 源码切换 | 看 CSV 表格或离线网页成品时直接一键切换 |
