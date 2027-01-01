# Demo 03（轻演示）：每周五自动扫描工作目录生成一页周报草稿

对应手册 **第 13 节 `Automations` 定时任务**。

## 为什么选这个场景？

每周五下班前，最耗神的事往往不是写周报本身，而是翻遍文件夹回忆“我这周一到周四到底改了哪几份文档、开了哪些会”。

把这件事交给 Antigravity 的 `Automations`，你可以让它每周五下午自动扫一遍指定工作目录里**最近 7 天新增或改过的文件**，提炼出一页干净的 Markdown 周报草稿，你下班前扫一眼微调两句就能发出去。

## 3 步配置方法

1. 点击左侧栏 **`Automations`**，选择右上角 **`New`**（或点 `Create with Prompt` 一句话生成）；
2. 按下面建议填写参数：
   - **任务名称**：`周五自动汇总周报草稿`
   - **运行时间**：每周五 `17:00`（Cron 表达：`0 17 * * 5`）
   - **关联项目**：选择你的日常工作文件夹（例如 Demo 01 的 `organized/` 或你自己的工作文档目录）
   - **Runs in（运行上下文）**：强烈推荐选 **`New conversation each run`**（每次新开独立对话），避免把旧周报上下文越滚越长、也不打乱你日常主力窗口；
   - **指令内容**：直接复制同目录下的 [`automation-prompt.md`](automation-prompt.md)；
3. **关键一步**：通过对话新建的任务默认是暂停状态，回到 `Automations` 列表里把右侧开关拨成**开启**，并在 `System → Application` 确认打开了 `Prevent sleep`（如果希望电脑关机也跑，可把目标同步至云端并连接 `Remote Agents`）。

示例产出可参考同目录下的 [`sample-weekly-report.md`](sample-weekly-report.md)。
