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

# 全部测试（20 项）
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
app/ai/             AI 决策层：策略推荐/风险雷达与三级预警/指令解析/LLM（确定性规则优先）；config_store 持久化 LLM/工具/opencode 配置
app/agent/          数智员工：工具注册表(tools)/智能体循环(loop)/MCP 桥接(mcp_server)/opencode 生成(opencode_gen)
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

源码在 `frontend/`，`npm run build` 产物输出到 `app/static/`（已提交，供 `uvicorn` 直接托管）；生产镜像由 Dockerfile 多阶段构建重新生成。技术栈：Vite + Vue3 + TypeScript + Pinia + UnoCSS + ECharts + Vue Router（hash 模式，免后端路由回退）。

- `src/api.ts`：axios 实例 + JWT 拦截（401 自动跳登录）+ 全部类型化接口。
- `src/stores/`：`auth`（登录/角色）、`data`（主数据/排产版本/策略建议/风险雷达/三级预警/可行性）、`theme`（亮/暗主题 + 主题色，持久化 localStorage，通过 `apply()` 改写 `html[data-theme]` 与 `--accent*` CSS 变量）、`tab`（多页签状态，首页固定 affix）。
- `src/views/`：`LoginView`（分栏品牌页 + 表单）/ `DashboardView`（看板 + 三级预警 + 双口径）/ `DispatchView`（派工·OEE·产能）/ `KioskView`（车间电子屏，30s 自动刷新）/ `AdminView`（账号·审批·审计）/ `AiConfigView`（AI 配置）。
- `src/layouts/BasicLayout.vue`：Soybean 风格外壳 = 侧边栏 + 顶栏 + 页签栏 + 内容区，挂载全局 `ChatSidebar` 与 toast。
- `src/components/layout/`：`Sidebar`（可折叠菜单，logo + 图标 + 折叠态）/ `GlobalHeader`（面包屑 + 刷新/全屏/主题下拉/用户下拉）/ `TabBar`（多页签 + 右键菜单）/ `GlobalBreadcrumb`。
- `src/components/common/`：`AppIcon` + `icons.ts`（内置线性 SVG 图标集，避免运行时拉取图标字体）。
- `src/components/`（业务）：`GanttChart`（ECharts custom 系列甘特，可点击报工，颜色随主题变量读取）、`RiskRadar`、`StrategyPanel`、`AiChat`、`ReportModal`（报工即采工时）、`Pill`。
- 主题 token 在 `src/styles.css`（亮/暗双主题 CSS 变量 + 卡片/按钮/胶囊/表格/表单组件类，语义色含 `--ok-soft` 等）+ `uno.config.ts`（颜色映射到 CSS 变量）。菜单/页签单一事实源在 `src/router.ts` 的 `MENU_ROUTES`（name + title + icon + roles）。
- 开发：`cd frontend && npm run dev`（Vite 代理 `/api` 到 :8000）。改后端数据结构时同步更新 `src/types.ts`。

## 数智员工（AI Agent / CLI / opencode）

三层能力共用同一份工具注册表 `app/agent/tools.py`（15 个工具：排产/主数据/交期/三级预警/风险雷达/KPI/报工/事件/产能/OEE/派工/策略），工具名与 JSON Schema 单一事实源：

- **前端对话侧边栏** `frontend/src/components/ChatSidebar.vue`（全局可开合，kiosk 下隐藏）：右下角悬浮按钮点开即聊，下达「排产/查交期/报工/登记异常」指令组织生产，多轮 `session_id` 连续。后端 `POST /api/ai/agent/chat`（`app/api/agent.py`），由 opencode 驱动（**替代原生智能体循环**）。
- **opencode 落地**：`app/agent/opencode_client.py` 以子进程 `opencode run --auto --format json [--session id]` 驱动 opencode，解析 NDJSON（`type=text` 取 `part.text`、`type=error` 取错误、每条带 `sessionID`），注入 `APS_LLM_*` 环境变量；`app/agent/mcp_server.py` 用 mcp 2.x 低层 API（`Server(on_list_tools=, on_call_tool=)`）把工具暴露为 stdio MCP；`app/agent/opencode_gen.py` 生成 `opencode.json`（V1 格式：`provider` @ai-sdk/openai-compatible + `permission` 收紧 + `mcp.aps` 本地 stdio）与 `AGENTS.md`。
- **本地智能体循环**（兜底）`app/agent/loop.py`：OpenAI 工具调用协议（`tool_calls`），`POST /api/ai/run`，配好 LLM API Key 即用、无需 opencode；opencode 不可用时的回退路径。
- **CLI** `python -m app.cli`（click，已随 uvicorn 安装）：`solve/master/feasibility/warnings/radar/kpi/schedule/versions/diff/report/event/capacity/oee/dispatch/advice` + `config get|set|test` + `agent ask|opencode|export-opencode|tools`。直接驱动排产内核，不起 Web 服务。
- **配置页** `/ai`（仅 admin）：LLM(base_url/api_key/model/温度/超时)、工具开关、opencode，含测试连接/试运行/生成 opencode.json。配置持久化 `data/ai_config.json`（gitignore），密钥读取打码、写入仅 admin。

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

- conftest 在 import `app.main` **之前**设置环境变量（`DATABASE_URL=sqlite:///./data/test_aps.db`、`AUTH_REQUIRED=1`、`AUTO_SCHEDULE_ON_START=0`、固定 admin 口令），并在会话开始时删除旧测试库。因此**不要**在 conftest 之前 import 任何 `app.*`，否则会拿到错误的 DB 配置。
- `client` fixture 是已用 admin 登录、带 `Authorization` 头的 TestClient，大多数接口测试直接用它；`operator_client` 用于验证 RBAC。
- 测试跑在独立的 `data/test_aps.db`，不会污染运行库。
- `tests/test_engine.py::test_cpsat_respects_constraints` 依赖本机安装 OR-Tools（`pip install ortools`）；未装时该用例失败，其余用例通过（引擎自动降级启发式）。

## 已知边界（改代码时注意）

- 换型仍是路由内固定装夹时间（默认 2H），未做 sequence-dependent setup；首件检验（默认 1H）占设备但作为固定附加值；订单不拆批；物料齐套体现为 `material_ready_at`（可开工时间）。
- 五轴 1 台/人：以「五轴高级铣工 `machines_per_person=1`」近似实现（保守口径），未在求解器里对五轴工序单独限容。
- 看管比按「人」为单一属性（未按工序分档精细化），取值见 `seed.py`；生产编号编码规则（表号规）为占位规则 `YM+年月-流水`，正式版需替换 `excel_io.generate_production_no()`。
- 求解是单进程同步调用，超过约 200 道工序建议按产品族分窗求解或改任务队列。
- SQLite 只适合单车间（<20 并发）；多车间直接用 PostgreSQL。
