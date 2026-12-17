# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概览

「精密加工 AI 智能排产与进度管控系统」：面向多品种小批量精密加工车间的有限产能排产 + 交付风险预警 + 现场进度管控内核。核心是一个可求解的约束模型（OR-Tools CP-SAT），把「订单—工艺—设备—人员技能—班次日历」建成问题，产出设备/人员级计划，并支持事件驱动滚动重排与计划治理。大模型（LLM）是**可选增强项**，不配置 `LLM_API_KEY` 时所有结论由确定性规则给出。

## 常用命令

依赖安装、lint、测试、运行（`Makefile` 提供快捷入口，但用 Unix 语法；Windows 下直接跑底层命令）：

```bash
# 安装（运行时 + 开发）
pip install -r requirements.txt -r requirements-dev.txt

# 本地开发运行（首次启动自动建库、建管理员、灌演示数据并排产一次）
uvicorn app.main:app --reload --port 8000

# lint（ruff 规则见 pyproject.toml：line-length 110 / py312 / 选择 E,F,I / ignore E501）
ruff check app tests scripts

# 全部测试（53 项）
pytest -q

# 单个测试
pytest tests/test_engine.py::test_heuristic_respects_constraints -q

# 命令行演示 + 导出甘特图
python scripts/demo.py --plot

# 生产部署（PostgreSQL + API，docker compose）
cp .env.example .env   # 填入 AUTH_SECRET / ADMIN_PASSWORD / POSTGRES_PASSWORD
docker compose up --build -d
docker compose logs -f api

# 前端（frontend/，Vue3 + Vite + Pinia + UnoCSS + ECharts）
cd frontend && npm install    # 首次
cd frontend && npm run dev    # 开发模式（Vite 热更新，/api 代理到 :8000）
cd frontend && npm run build  # 构建产物输出到 ../app/static，由 FastAPI 托管
```

## 架构总览

分层自上而下（依赖方向单一：上层依赖下层，下层不反向依赖）：

```
app/main.py         FastAPI 入口：lifespan(建库/建管理员/灌数/启动排产)、鉴权装配、可观测性中间件、静态看板挂载
app/api/routes.py   排产/主数据/报工/AI/可行性/预警/Excel 导入导出接口（挂 router 时统一加 auth_guard）
app/api/pro.py      鉴权、账号、计划审批发布、派工/OEE/产能/审计接口
app/api/agent.py    AI 配置读写、连接测试、智能体运行接口（/api/ai/*）
app/security.py     口令(PBKDF2) + JWT(HS256) + 角色依赖，无第三方鉴权库
app/ops.py          不参与求解的生产能力：审计、计划状态机、回滚、派工、OEE、产能
app/services.py     业务服务层：把 DB 主数据翻译成排产 Problem（能力匹配/看管比/双日历/三段冻结），执行求解并落库版本
app/feasibility.py  第 1 级：交期可行性测算（无限产能，秒级负荷热力图与理论完工日）
app/excel_io.py     Excel 导入/导出（唯一数据交换格式）+ 生产编号生成
app/engine/         求解引擎：纯领域模型，不 import 数据库/Web 层（可单独单测）
app/ai/             AI 决策层：策略推荐/风险雷达与三级预警/指令解析/LLM（确定性规则优先）；config_store 持久化 LLM/多 API 源/路由/工具/opencode 配置
app/agent/          数智员工：工具注册表(tools)/流式事件协议(events)/智能体循环(loop)/引擎编排(stream)/会话历史(history)/opencode 服务端客户端(opencode_http)/CLI 驱动(opencode_client)/MCP 桥接(mcp_server)/opencode 生成(opencode_gen)
app/models.py       核心业务表（产品/工艺/设备/人员/订单/版本/报工/事件）
app/models_ext.py   生产化扩展表（账号/审计/审批）
app/seed.py         演示车间数据（对齐一木乐业：34 台设备 / 32 名人员 / 真实编号）
app/cli.py          数智员工 CLI 控制系统（click，python -m app.cli，直接驱动排产内核）
app/static/         前端构建产物（由 frontend/ 生成，FastAPI 挂载在 / 与 /static）
```

关键分层契约：`app/services.py:build_problem()` 把 SQLAlchemy 主数据翻译成 `app/engine/model.py` 里的 `Problem` 数据类（`Task`/`WorkCenter`/`Operator`/`FixedAssignment`），求解器只消费这个纯 Python 对象，返回统一的 `{assignments, unscheduled, status, solver, solve_seconds, objective}` 字典。`assignments` 的键是 `task_key = f"{order.code}-{routing.seq}"`（`order.code` 即生产编号）。测试求解器时直接构造 `Problem`，无需碰数据库。

v2 关键语义（对齐一木乐业真实车间）：
- **设备能力矩阵**：`WorkCenter.capabilities` 是「工序类型 -> 优先等级」（1 首选 / 2 补位 / 3 仅紧急）。`build_problem` 据此选 eligible_machines 并把 `machine_penalty = level-1` 交给求解器计入目标（补位有代价）。
- **一人多机看管比**：`Operator.machines_per_person` 是硬约束——CP-SAT 用 `AddCumulative(intervals, demands=1, cap)`、启发式按重叠区间计数，允许同一人同时看管多台设备。
- **双日历**：设备按 24H×6 天连续计产能；人员每日 04:00–08:00 为无人窗口（`calendar.unattended_gap_blocks()`），作为操作工不可用区间进入约束。
- **双口径交期**：`Task.due`（客户要求，KPI 主口径）与 `Task.planned_due`（内部承诺），看板同屏展示。
- **三段冻结 + 最小扰动**：已开工/冻结窗口内工序为 `FixedAssignment` 硬冻结；未来 2–7 天为半冻结（锁定设备只平移、`disturbance_weight=200`）；7 天外自由重排（`disturbance_weight=10`），CP-SAT 对「移动」计罚项。

## 前端（frontend/，Vue3 SPA）

源码在 `frontend/`，`npm run build` 产物输出到 `app/static/`（已提交，供 `uvicorn` 直接托管）；生产镜像由 Dockerfile 多阶段构建重新生成。技术栈：Vite 6 + Vue 3.5 + TypeScript + Pinia + **Naive UI 2.45**（按需自动引入）+ UnoCSS 66 + ECharts + Vue Router 4（hash 模式，免后端路由回退）。外观对齐官方 Soybean Admin v2.3.1（MIT）：官方 `@sa/*` 是 pnpm workspace 包、npm 上不存在，已把用到的源码移植进 `src/sa/`（`color` 色阶 / `materials` AdminLayout·PageTab / `hooks` / `uno-preset`）。

- `src/api.ts`：axios 实例 + JWT 拦截（401 自动跳登录）+ 全部类型化接口（沿用，未改）。
- `src/theme/` + `src/store/modules/theme/`：官方主题体系——`settings.ts`（主题色/亮暗/布局模式/页签样式/圆角/跟随系统，持久化 localStorage）、`vars.ts`、`preset/` 四套预设；theme store 把色阶写成 `--primary-color`（空格分隔 RGB）+ 各色阶 CSS 变量，并生成 Naive `themeOverrides`。默认亮色 + 靛蓝 `#646cff`。
- `src/store/modules/`：`auth`（同时暴露官方 `userInfo/isLogin` 与旧 `token/user/role/isAdmin/canPlan`）、`data`（主数据/排产版本/策略建议/风险雷达/三级预警/可行性）、`route`（静态路由表 → 菜单/面包屑，按角色过滤）、`tab`（多页签，持久化）、`app`、`theme`。
- `src/router/`：`routes/index.ts` 静态路由表（`meta.roles` 控权限：`/ai` 仅 admin，`/agent`、`/admin` admin/planner；无 roles 即登录可用），`guard/`（登录校验、角色 403、标题、进度条），hash 模式。菜单/页签/面包屑单一事实源是路由表（已无 `MENU_ROUTES`）。
- `src/layouts/`：`base-layout`（侧边栏+顶栏+页签外壳）+ `blank-layout`（登录/403/404/数智员工）；`modules/global-*`（sider/header/logo/menu 竖向+横向/tab 含右键菜单/breadcrumb/content/footer/search）+ `theme-drawer`（外观/布局/通用/预设）。
- `src/components/custom/`：`svg-icon` + `icons.ts`（图标名 → `~icons/*` 编译期内联的静态映射表，不运行时拉取）、`button-icon`、`wave-bg`。
- `src/views/`：`LoginView`（波纹背景 + 居中卡片）/ `DashboardView`（KPI/三级预警/甘特+AI 列/明细四页签，NDataTable）/ `DispatchView`（派工·OEE·产能热力，NDataTable）/ `KioskView`（电子屏，固定深色自含 token）/ `AdminView`（NSteps 审批 + 账号 + 审计流水）/ `AiConfigView`（API 源/路由/工具开关/扩展引擎）；`_builtin/` 403·404。
- `src/components/`（业务自研件，图标走 `SvgIcon`、状态胶囊走 `NTag`）：`GanttChart`（ECharts custom 甘特，点击报工，主题色直接读主题 store 的 `themeColors`/`darkMode`）、`RiskRadar`、`StrategyPanel`、`AiChat`、`ReportModal`；数据小件 `AnimatedNumber`/`RingProgress`/`Sparkline` 在 `src/components/common/`。
- 语义 token 层：`src/styles.css` 提供语义别名（`--accent/--ok/--warn/--bad/--info/--bg/--panel/--ink/--line/--text-*` 等），全部**派生自官方主题 token**（`--primary-*`/`--success-*`/`--warning-*`/`--error-*`/`--layout-bg-color`/`--container-bg-color`/`--base-text-color`），暗色经 `html.dark` 自动翻转；不再有 `applyLegacyThemeBridge()` JS 写色。旧的 `Pill`/`AppIcon`/`ToggleSwitch`/`ToastHost`/`v-tip` 已删除（分别迁到 `NTag`/`SvgIcon`/`NSwitch`/`window.$message`/`NTooltip`，`Pill` 的 tone→type 映射见 `src/utils/tone.ts`）。
- 开发：`cd frontend && npm run dev`（Vite 代理 `/api` 到 :8000）。`npm run build` 在本机需先设 `TMP/TEMP/TMPDIR=frontend/.tmp-esbuild`（esbuild 临时目录权限）。改后端数据结构时同步更新 `src/types.ts`。

## 数智员工（AI Agent / CLI / opencode）

三层能力共用同一份工具注册表 `app/agent/tools.py`（18 个工具：排产/主数据/交期/三级预警/风险雷达/KPI/报工/事件/产能/OEE/派工/策略/技能），工具名与 JSON Schema 单一事实源：

- **前端工作台** `frontend/src/agent/`（独立全屏三栏页，路由 `/agent`，顶层路由不在 `base-layout` 外壳下，仅 admin/planner；菜单、顶栏按钮与 `Ctrl+K` 三个入口）：左栏会话与工具箱（`AgentLeftRail`）/ 中栏对话（`AgentChatPane` + `AgentMessage` + `AgentComposer`）/ 右栏执行轨迹（`AgentTracePanel`）+ 产出卡片（`AgentArtifactsPanel` + `cards/*.vue`）。对话状态在 `useAgentChat.ts`（`AgentWorkbench` 实例化一次并 `provide`，子组件 `inject`），产出卡片在 `useAgentArtifacts.ts`（工具跑完后按工具名映射到卡片并拉现有接口；**恢复历史会话时卡片是当前实时数据，标「实时」**）。走 **SSE 流式**端点 `POST /api/ai/agent/chat/stream`（`app/api/agent.py`）：正文增量渲染、工具进度芯片、随时停止、引擎切换；正文用 `src/utils/markdown.ts` 渲染（先转义再按白名单语法替换，流式时补齐未闭合标记）。界面不出现 opencode 字样（引擎显示为「内置 / 扩展」）。原右下角悬浮 `ChatSidebar.vue` 已删除。
  - **@ 引用上下文**：`context.ts` 把选中的版本/订单/设备/人员拼成一行前缀 `> 上下文：…` 随消息发出并落库（纯前端，后端不改），恢复历史时 `parseContextLine` 拆回芯片；会话标题在 `history._title()` 里剥掉这行前缀。
  - **权限模式**（默认只读）：输入框左下角切换「只读 / 可执行」，写入 `localStorage` 的 `aps_agent_mode`，随请求体 `mode: read|write` 传给后端。
  - **自动巡检**：`AgentAutomations.vue`（新建/编辑/启停/立即运行/运行记录/在对话中追问）。
  - **技能库**：`AgentSkills.vue`（列表/新建/编辑/启停/导入/删除）；后端 `app/agent/skills.py` + `models_ext.AgentSkill` 全局共享，`skill_catalog()` 把启用技能注入 `loop.py` 系统提示，数智员工可经 `create_skill`/`list_skills`/`delete_skill` 三个工具自主沉淀与维护技能；导入支持 JSON / Markdown(frontmatter) / 纯文本（`POST /api/ai/skills/import`）。
- **权限模式（后端）**：`app/agent/tools.py` 的 `tool_schemas(allow_write)` / `execute_tool(..., allow_write)`——只读时不给模型写工具（`WRITE_TOOLS` = `solve_schedule` / `report_progress` / `register_event` / `create_skill` / `delete_skill`），强行调用直接返回「只读模式，未执行」不落库；`loop.py` 只读时追加系统提示；`stream.py` → `opencode_client.py` → `opencode_http.py` 透传 `readonly`，扩展引擎经 `APS_AGENT_READONLY=1` 注入 MCP 桥接（`mcp_server.py`），共享的 `opencode serve` 进程在模式变化时重启（会话随之重开，界面收到 `phase=session-reset` 状态事件）。流式端点 `mode` 缺省 `write`，保持既有调用方行为；审计里记模式。
- **自动巡检（后端）** `app/agent/automation.py` + `models_ext.AgentAutomation/AgentAutomationRun`：8 种巡检（三级预警/风险雷达/产能/可行性/KPI/派工/OEE/策略）全部只跑只读工具、**不调大模型**，结果压成统一「摘要卡」（标题/结论/指标/表格/提示）；`run_due()` 用「比对 `next_run_at` 的原子 UPDATE」认领，多进程不重复跑，错过不补跑；lifespan 起守护线程（`AGENT_AUTOMATION_ENABLED=0` 可关，`AGENT_AUTOMATION_POLL_SECONDS` 调轮询间隔）。接口 `GET/POST /api/ai/automations`、`GET /api/ai/automations/kinds`、`PATCH/DELETE /api/ai/automations/{id}`、`POST /api/ai/automations/{id}/run`、`GET /api/ai/automations/{id}/runs`，按账号隔离，planner/admin 可用，写操作审计。
- **会话历史** `app/agent/history.py` + `models_ext.ChatSession/ChatMessage`（按账号隔离）：流式端点传 `chat_id` 即续接（上下文与外部引擎会话号都从历史取），不传则新建；用户提问开流前落库，助手回复结束后落库（中途断开也存已生成部分，含推理链/工具最终状态（含 `args`）/错误/引擎/耗时）；`GET/DELETE /api/ai/chat/sessions[/{id}]` 供工作台左栏列出、还原与删除。
- **多 API 源与路由** `app/ai/config_store.py`（`sources` / `routing`，`llm` 保留并镜像主用源）：`resolve_route()` 给出「主用 → 备用 → 其余启用源」，`failover` 关闭时只用主用；`app/ai/llm.py` 按顺序调用，**尚未产出内容**前失败自动切源并产出一条 `switch` 增量（loop 转成 status 事件），已产出内容后不再换源；`POST /api/ai/sources/{id}/activate` 一键切换（原主用降为备用），`POST /api/ai/config/test` 可按 `source_id` 或未保存参数测试。配置文件路径可用 `APS_AI_CONFIG` 覆盖（测试用）。
- **流式事件协议** `app/agent/events.py`（前后端单一事实源）：`start` / `session` / `status` / `reasoning` / `delta` / `tool` / `error` / `done`，另含工具中文标签与结果摘要；`app/agent/stream.py` 负责引擎选择（`engine=auto|local|opencode`，默认内置循环，opencode 不可用自动降级，未配 Key 走规则兜底）。
- **opencode 落地**：`app/agent/opencode_http.py` 拉起 `opencode serve`（全局复用一个进程，`/session`、`/session/{id}/message`、`/event` SSE、`/permission/{id}/reply`、`/session/{id}/abort`；请求一律 `trust_env=False`，避免代理把 localhost 转走），`message.part.delta` 即 token 级增量，`message.part.updated` 给出片段类型与工具状态；`StreamState` 负责归一化（忽略用户片段与其他会话）。`app/agent/opencode_client.py` 负责引擎入口：服务端不可用时回退 `opencode run --auto --format json` 子进程（片段级，stdin 接 DEVNULL 否则非 TTY 下会等输入）。`app/agent/mcp_server.py` 用 mcp 2.x 低层 API（`Server(on_list_tools=, on_call_tool=)`）把工具暴露为 stdio MCP；`app/agent/opencode_gen.py` 生成 `opencode.json`（V1 格式：`provider` @ai-sdk/openai-compatible + `permission` 收紧 + `mcp.aps` 本地 stdio）与 `AGENTS.md`。可选 `APS_OPENCODE_DATA_HOME` 把 opencode 的数据/配置/缓存目录挪走（主目录不可写时用）。
- **本地智能体循环**（默认引擎）`app/agent/loop.py`：OpenAI 工具调用协议 + `stream=true`，token 级增量与工具事件；网关不支持流式时回退 `llm.chat_raw`。`run_agent_stream()` 是生成器，`run_agent()`（`POST /api/ai/run`）只是消费它。
- **CLI** `python -m app.cli`（click，已随 uvicorn 安装）：`solve/master/feasibility/warnings/radar/kpi/schedule/versions/diff/report/event/capacity/oee/dispatch/advice` + `config get|set|test` + `agent ask|opencode|export-opencode|tools`。直接驱动排产内核，不起 Web 服务。
- **配置页** `/ai`（仅 admin）：多 API 源（名称/Base URL/密钥/模型/温度/超时/启用，填完点「确定」即生效）、路由（主用/备用/故障自动切换、按源测试）、智能体参数、工具开关、扩展引擎。配置持久化 `data/ai_config.json`（gitignore，可用 `APS_AI_CONFIG` 改路径），密钥读取打码、写入仅 admin。

注意：`routes.py` 的 `POST /api/ai/chat` 是**确定性自然语言调度**（`nlu.parse_instruction`），与 opencode 对话端点 `POST /api/ai/agent/chat` 是两个不同接口，勿混淆。

注意：opencode 本机为 1.x（V1 配置格式 `provider`/`permission`）；升级到 opencode2 需改用 V2（`providers`/`permissions`）格式。`mcp>=2.0`（FastMCP 已更名 MCPServer，本桥接用低层 Server 回调避开版本差异）。`config_store` 优先级：环境变量 `LLM_*` → `ai_config.json` → 默认值。

## 时间坐标系（理解排产的关键）

求解引擎**全部在「可生产分钟」坐标下计算**，不直接用自然时间。`app/engine/calendar.py` 的 `ShopCalendar` 把日历切成连续的 work-segment，`to_wm()` 自然时间→生产分钟、`to_datetime()` 反向换算、`block()` 把故障/请假自然时间区间转成不可用区间，这样能避免休息日造成的资源空洞影响约束建模。v2 默认设备日历为 24H×6 天（周一~周六），`workday_windows=[(0, 24*60)]`；人员每日 04:00–08:00 无人窗口由 `unattended_gap_blocks()` 单独生成。凡是在引擎里看到的 `start`/`end`/`due`/`duration`/`horizon` 都是分钟坐标，落库前用 `calendar.to_datetime()` 还原。`ops.py` 里 OEE/产能的班次分钟是另一套独立口径（每日 12 小时、周日休），与引擎日历是两份代码，改班次定义时两处都要看。

## 求解与降级

- 默认 CP-SAT（`app/engine/cpsat_solver.py`），OR-Tools 是可选依赖：导入失败时 `cpsat_available()` 返回 False，自动降级到启发式 `app/engine/heuristic.py`（列表调度，也用于「排产预演」和 warm-start）。
- `strategy="auto"` 时先用启发式做一次预演，`app/ai/strategy.py:recommend_strategy()` 按拖期占比/瓶颈利用率/品种混杂度/紧急单数选出策略与目标权重；`strategy="changeover"` 直接走启发式成组调度。
- `run_schedule()`（`app/services.py`）求解后**总是新建一个 `ScheduleVersion`**，不原地改：新版本通过 `parent_id` 指向上一版本形成链，重排后可用 `/api/schedule/diff` 输出版本差异。
- 三段冻结 + 最小扰动：已开工/已完工，以及冻结窗口（`FREEZE_HORIZON_MINUTES`，默认 120 分钟）内即将开工的工序，作为 `FixedAssignment` 进入模型原样保留；未来 2–7 天（`SEMI_FREEZE_DAYS`）半冻结只平移不换机、7 天外自由重排，二者通过 `disturbance_weight` 进入 CP-SAT 罚项。
- 两级排产：`/api/feasibility`（`app/feasibility.py`，无限产能秒级测算交期可行性 + 超载工序热力图）→ `/api/schedule/solve`（有限产能 CP-SAT）。

## 计划治理状态机（`app/ops.py`）

任何重排先落「草稿」，经审批才下发。状态机 `_ALLOWED`：`ok→submitted→approved→published→archived`，`rejected` 可重新 `submitted`。`planner/admin` 可提交/审批/发布；`admin` 可直接发布 `submitted`（应急通道）。发布时旧的 `published` 自动转 `archived`（避免双基线）。回滚 = 把历史版本**克隆**成新版本并 `parent_id` 指向当前版本，历史记录永不篡改。所有写操作经 `ops.audit()` 落 `audit_logs`。

## 配置与环境变量

全部配置走环境变量（`app/config.py` + `services.py`/`security.py` 里的 `os.getenv`），无配置文件。关键变量：`DATABASE_URL`（默认 SQLite，生产用 `postgresql+psycopg://...`）、`AUTH_REQUIRED`（默认 1，生产禁止置 0）、`AUTH_SECRET`（JWT 签名密钥，未配置时生成临时密钥并在重启后失效）、`ADMIN_USERNAME`/`ADMIN_PASSWORD`（仅账号表为空时创建管理员）、`FREEZE_HORIZON_MINUTES`（默认 120）、`SEMI_FREEZE_DAYS`（默认 7）、`PLAN_DAYS`（默认 14）、`SOLVE_TIME_LIMIT`、`CORS_ORIGINS`、`AUTO_SCHEDULE_ON_START`。数据库连接在 `app/database.py`：`init_db()` 同时 import `models` 与 `models_ext` 以注册全部表。

## 测试约定（务必先读 `tests/conftest.py`）

- conftest 在 import `app.main` **之前**设置环境变量（`DATABASE_URL=sqlite:///./data/test_aps.db`、`AUTH_REQUIRED=1`、`AUTO_SCHEDULE_ON_START=0`、固定 admin 口令、`APS_AI_CONFIG=data/test_ai_config.json`），并在会话开始时删除旧测试库与旧测试配置。因此**不要**在 conftest 之前 import 任何 `app.*`，否则会拿到错误的 DB / AI 配置（带上本机真实密钥去调大模型）。
- `client` fixture 是已用 admin 登录、带 `Authorization` 头的 TestClient，大多数接口测试直接用它；`operator_client` 用于验证 RBAC。
- 测试跑在独立的 `data/test_aps.db`，不会污染运行库。
- `tests/test_engine.py::test_cpsat_respects_constraints` 依赖本机安装 OR-Tools（`pip install ortools`）；未装时该用例失败，其余用例通过（引擎自动降级启发式）。

## 已知边界（改代码时注意）

- 换型仍是路由内固定装夹时间（默认 2H），未做 sequence-dependent setup；首件检验（默认 1H）占设备但作为固定附加值；订单不拆批；物料齐套体现为 `material_ready_at`（可开工时间）。
- 五轴 1 台/人：以「五轴高级铣工 `machines_per_person=1`」近似实现（保守口径），未在求解器里对五轴工序单独限容。
- 看管比按「人」为单一属性（未按工序分档精细化），取值见 `seed.py`；生产编号编码规则（表号规）为占位规则 `YM+年月-流水`，正式版需替换 `excel_io.generate_production_no()`。
- 求解是单进程同步调用，超过约 200 道工序建议按产品族分窗求解或改任务队列。
- SQLite 只适合单车间（<20 并发）；多车间直接用 PostgreSQL。
