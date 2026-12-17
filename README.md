# 精密加工 AI 智能排产与进度管控系统

![version](https://img.shields.io/badge/version-v2-4f8cff) ![license](https://img.shields.io/badge/license-MIT-22d3ee) ![stack](https://img.shields.io/badge/stack-FastAPI%20·%20Vue3%20·%20CP--SAT-3a6fe0) ![ai](https://img.shields.io/badge/AI-opencode%20·%20数智员工-8b5cf6)

面向多品种、小批量精密加工车间的 **有限产能排产 + 交付风险预警 + 现场进度管控** 系统。它把“订单—工艺—设备—人员技能—班次日历”建成可求解的约束模型，用 CP-SAT 生成可执行的设备/人员级计划，并在设备故障、紧急插单、人员缺勤、批量变更时冻结已开工工序、滚动重排剩余任务。

> 定位：不是一个“大而全”的 MES，而是车间最缺的那一层——**能算、能改、能解释的智能排产与进度控制内核**。

**v1.1 生产化基线**：在原型基础上补齐了账号与 RBAC、计划“提交—审批—发布—回滚”状态机、全量审计、派工单、OEE 与 7 天产能负荷、冻结窗口（默认 120 分钟）、逾期订单自动加权、健康检查/指标端点、PostgreSQL 与容器化部署、GitHub Actions CI（lint + 测试 + 镜像冒烟）。目标不是能演示，而是能在车间连续运行。

**v2 对齐真实车间（一木乐业）**：演示数据替换为真实台账（34 台设备 + 1 个质检工位 / 32 名人员 / 真实编号 YM-SC-CNC03…）；求解模型新增**设备优先等级与补位**（三轴首选三轴、不足时四轴/五轴补位）、**一人多机看管比**（CP-SAT AddCumulative，同一人同时看管多台设备）、**双口径交期**（客户要求 vs 内部承诺）、**三段冻结 + 最小扰动重排**、**双日历**（设备 24H×6 天、人员每日 04:00–08:00 无人窗口）、**交期可行性测算**（无限产能秒级预警）、**三级交期预警**（红 3 天 / 黄 7 天 / 橙齐套）、**Excel 导入导出与生产编号**、**车间电子屏**与**工位报工即采工时**。

![AI 排产甘特图](docs/images/gantt-demo.svg)

> 📖 **文档导航**：[产品介绍书（图文详实）](docs/产品介绍书.md) · [推广书](docs/推广书.md) · [系统架构](docs/03-系统架构.md) · [AI 设计](docs/04-AI设计.md) · [部署与实施](docs/05-部署与实施.md) · [运维手册](docs/07-运维手册.md)
>
> 📄 **PDF 版**：[README](README.pdf) · [产品介绍书](docs/产品介绍书.pdf) · [推广书](docs/推广书.pdf)

## 1. 项目背景与现场问题

精密加工车间的典型管理流程是：订单评审 → 工艺路线/工时定额 → 物料齐套 → 排产 → 派工 → 报工 → 异常处理 → 交期复盘。深入现场后最容易发现的四个断点：

| 现场现象 | 管理后果 | 系统对策 |
|---|---|---|
| 排产靠 Excel + 老师傅经验 | 插单后全表重排，计划不可信 | 约束模型 + 一键重排，冻结已开工任务 |
| 只看设备不看人 | 高精度设备开着，却没有合格操作者 | 人员技能矩阵进入排产约束 |
| 交期靠“催” | 紧急订单保护不了，普通订单被无限推后 | 优先级加权拖期目标 |
| 报工与计划两张皮 | 进度靠电话问，延期发现太晚 | 报工回写 + 风险雷达 + 偏差预警 |

## 2. 功能一览

- **有限产能排产**：设备能力矩阵（工序类型 × 优先等级）、精度等级、人员技能等级、一人多机看管比、班次日历、工序先后、批量工时、换型准备（2H）与首件检验（1H）全部进入模型。
- **设备优先等级与补位**：三轴工序首选三轴设备，产能不足时四轴/五轴空闲设备补位，补位计入目标罚项。
- **双求解引擎**：OR-Tools CP-SAT（默认，看管比用 AddCumulative）+ 列表调度启发式（兜底/预演），任一不可用时自动降级。
- **交期可行性测算**：无限产能秒级展开工序链，输出每单理论完工日、按期与否、超载工序热力图。
- **AI 策略推荐**：先做启发式“排产预演”，再按拖期率、瓶颈利用率、品种混杂度、紧急订单数选择策略与目标权重，并给出可回溯的理由。
- **交付风险雷达 + 三级预警**：逐单给出计划完工、双口径交期余量、风险等级与主因；交期前 7 天黄 / 3 天红 / 齐套前 3 天橙。
- **自然语言调度**： “YM-SC-CNC03 故障停机 4 小时，重新排产”“YM2512-0001 加急”——规则解析为主，可选大模型兜底。
- **事件驱动重排 + 最小扰动**：故障、缺勤、插单、批量变更写入事件表，自动生成新版本并输出“哪些工序改了、改到哪里”的版本差异；三段冻结控制扰动范围。
- **进度管控看板**：6 项 KPI（数字滚动、环形进度、最近 12 个版本趋势线）、三级交期预警、设备甘特图（按车间分带、「现在」线、冻结锚点、三档缩放预设）、策略建议/风险雷达/自然语言调度、订单双口径交期与设备/技能/版本明细，全部来自同一份排产版本。
- **工位报工与电子屏**：点击甘特图工序条即弹出报工窗（良品/报废/实际工时，超报当场拦截），车间电子屏 30 秒自动刷新。
- **Excel 导入导出**：在制订单唯一交换格式，含生产编号自动生成与必填/枚举/日期校验。
- **数智员工（AI Agent）**：独立全屏工作台 `/agent`（菜单、顶栏按钮或 `Ctrl+K` 进入），三栏 = 会话与工具箱 / 对话 / 执行轨迹 + 产出卡片；**SSE 流式输出**（正文增量 + 工具进度芯片 + 随时停止），内置智能体循环（token 级流式）与 opencode（片段级流式、多轮会话）双引擎可切换；支持 **@ 引用上下文**、**只读 / 可执行权限模式**（默认只读）与**自动巡检**；另有 CLI 控制系统与前端配置页（LLM 密钥/模型/工具开关一键配置）。
- **计划治理**：任何重排都先落“草稿”，经提交、审批后才能发布到车间（审批页带流程步骤条与审批轨迹）；发布旧版本自动归档，回滚以克隆新版本实现，历史不可篡改。
- **账号与权限**：admin / planner / operator / viewer 四类角色，PBKDF2 口令散列 + JWT，登录失败锁定，全部写操作落审计表。
- **Soybean Admin 风格前端**：Vue3 + Vite + UnoCSS + Pinia + Naive UI + ECharts，可折叠侧边栏（滑动指示条）+ 顶栏 + 多页签标签栏，亮/暗双主题与主题色一键切换（圆形扩散过渡，图表同步重绘，默认亮色 + 靛蓝，四套预设可切换），骨架屏 + 分级入场。

### 界面一览

| 页面 | 用途 |
|---|---|
| 排产看板 | KPI、三级预警、设备甘特图（按车间分带）、策略建议、风险雷达、自然语言调度、订单双口径交期 |
| 派工 · OEE | 当日派工单、设备/整体 OEE、未来 7 天产能负荷 |
| 车间电子屏 | 大屏展示 KPI、三级预警与工序进度，30 秒自动刷新 |
| 数智员工工作台（/agent） | 独立全屏三栏：会话与工具箱 / 流式对话 / 执行轨迹 + 产出卡片；只读·可执行切换、@ 引用上下文、自动巡检 |
| 账号与审批 | 账号、角色、计划审批（流程步骤条 + 审批轨迹）、审计流水 |
| AI 配置页（/ai） | LLM 密钥/模型/工具开关（按分类分组）/opencode 一键配置 |

**界面截图**：

| 登录页 | 排产看板 |
|---|---|
| ![登录页](docs/images/login.png) | ![排产看板](docs/images/dashboard.png) |
| **甘特图特写（车间分带 · 现在线 · 冻结锚点）** | **点击工序条即报工** |
| ![甘特图特写](docs/images/gantt.png) | ![工序报工弹窗](docs/images/report-modal.png) |
| **亮色主题** | **主题面板（亮暗 · 主题色 · 预设）** |
| ![亮色主题看板](docs/images/dashboard-light.png) | ![主题面板](docs/images/theme-panel.png) |
| **侧边栏折叠态** | **派工 · OEE** |
| ![侧边栏折叠态](docs/images/sidebar-collapsed.png) | ![派工 · OEE](docs/images/dispatch.png) |
| **车间电子屏** | **数智员工工作台** |
| ![车间电子屏](docs/images/kiosk.png) | ![数智员工工作台](docs/images/agent-workbench.png) |
| **账号与审批** | **AI 配置页** |
| ![账号与审批](docs/images/admin.png) | ![AI 配置页](docs/images/ai-config.png) |

## 3. 系统架构

```mermaid
flowchart LR
    U[计划员 / 车间主管] -->|浏览器| FE[Web 看板<br/>甘特图 · 报工 · AI 对话]
    FE -->|REST| API[FastAPI 接口层]
    API --> AI[AI 决策层<br/>策略推荐 · 风险雷达 · 指令解析]
    API --> SVC[排产服务层<br/>建 Problem · 冻结 · 落版本]
    AI --> SVC
    SVC --> ENG[求解引擎<br/>CP-SAT / 列表调度]
    SVC --> DB[(SQLite / PostgreSQL<br/>主数据 · 版本 · 报工 · 事件)]
    ENG --> CAL[双日历<br/>设备 24H×6 天 · 人员 04-08 无人窗口]
```

**业务闭环**（订单 → 排产 → 审批 → 派工 → 报工 → 预警 → 重排）：

```mermaid
flowchart LR
    O[订单评审] --> F[交期可行性测算]
    F --> S[有限产能排产]
    S --> G[计划治理<br/>提交→审批→发布]
    G --> D[派工单]
    D --> R[工位报工]
    R --> W[风险雷达 · 三级预警]
    W -->|故障/插单/缺勤| EV[事件登记]
    EV --> S
```

## 4. 快速开始

```bash
git clone <你的仓库地址>
cd precision-ai-aps
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

> 前端（Vue3 + Vite）已构建并提交在 `app/static/`，`uvicorn` 启动即可直接访问；修改前端源码见下方「前端开发与构建」。

打开 <http://localhost:8000>，首次启动会自动建库、创建管理员（账号取自 `ADMIN_USERNAME`，默认 `admin`；口令取自 `ADMIN_PASSWORD`，未配置时为 `ChangeMe@2026`）、灌入 12 张演示订单并完成一次排产（约 8 秒）。接口文档在 `/docs`。

> 生产部署务必显式配置 `AUTH_REQUIRED=1`、`AUTH_SECRET`、`ADMIN_PASSWORD`，并在首次登录后修改口令。

Docker（单机 SQLite）：

```bash
docker build -t precision-ai-aps .
docker run -p 8000:8000 -e AUTH_SECRET="$(openssl rand -hex 32)" precision-ai-aps
```

Docker Compose（PostgreSQL + API，推荐生产）：

```bash
cp .env.example .env   # 填入 AUTH_SECRET / ADMIN_PASSWORD / POSTGRES_PASSWORD
docker compose up -d --build
curl -s localhost:8000/readyz
```

命令行演示（含甘特图导出）：

```bash
python scripts/demo.py --plot
```

测试：

```bash
pytest -q        # 44 项：引擎约束、API、AI、数智员工（流式对话、opencode 事件归一化、多源路由、会话历史）、鉴权/RBAC、计划状态机、OEE/派工/健康检查
ruff check app tests scripts
```

前端开发与构建：

```bash
cd frontend
npm install          # 首次
npm run dev          # 开发模式（Vite 热更新，/api 代理到 :8000）
npm run build        # 构建产物输出到 ../app/static，由 FastAPI 托管
```

## 5. 排产模型

**决策变量**：每道工序的开工时间 \(s_i\)，以及“设备-人员”配对选择 \(x_{i,m,w}\in\{0,1\}\)。

**硬约束**：

1. 每道工序恰好选择一组满足“设备能力矩阵 + 精度等级 + 人员技能等级”的组合；
2. 同一设备在同一时刻只能执行一道工序（NoOverlap）；同一人员同时看管台数不超过看管比（CP-SAT `AddCumulative`，一人多机）；
3. 同一订单按工艺路线严格先后（\(s_{i,k+1} \ge e_{i,k}\)）；
4. 工序必须完整落在同一工作日段内，不跨周日（设备日历 24H×6 天，跨夜不停）；
5. 设备故障、保养、人员缺勤、每日 04:00–08:00 无人窗口以不可用区间参与资源互斥；
6. 已开工/已完工及冻结窗口内工序硬冻结；冻结窗口外至未来 7 天半冻结（只平移不换机）；五轴仅高级人员。

**目标函数**（加权拖期 + 完工跨度 + 流程时间 + 设备补位罚项 + 最小扰动罚项）：

```
min  100 · Σ_o w_o · T_o   +   2 · C_max   +   Σ_i s_i
      +  penalty · Σ 补位选择   +   Σ_j 扰动权重 · moved_j
```

其中 `T_o = max(0, C_o - d_o)` 为订单拖期，`w_o` 为优先级权重（普通 5 / 较高 15 / 紧急 40），`C_max` 为完工跨度。补位设备（等级 2/3）计入代价以优先首选设备；重排时每个发生移动的工序计扰动成本（半冻结区 200、自由区 10）。不同策略只改变权重，不改变约束，保证计划始终可执行。逾期订单按每超期 2 小时 +1 自动加权（上限 +30），避免老单被持续后推。

**双日历**：设备按 24H×6 天连续计产能（周一~周六）；人员每日 04:00–08:00 为无人窗口。时间在“可生产分钟”坐标下建模，输出时换算为自然时间，避免休息日造成资源空洞。

## 6. AI 能力设计

| 模块 | 输入 | 输出 | 是否依赖大模型 |
|---|---|---|---|
| 策略推荐 | 启发式预演的交期/负荷/品种特征 | 策略、目标权重、置信度、逐条理由 | 否（可选改写） |
| 风险雷达 | 当前版本计划 + 设备利用率 | 订单风险等级/主因、瓶颈排队估计、技能缺口 | 否 |
| 指令解析 | 中文调度口语 | 意图 + 订单/设备/人员/时长/交期实体 | 否（可兜底） |
| 影响解释 | 重排前后版本 | 改期/换机工序数、拖期变化、AI 摘要 | 可选 |

大模型是**增强项而非依赖项**：不配置 `LLM_API_KEY` 时，全部结论由确定性规则给出；配置后仅用于把结构化结论改写成更自然的车间语言，不参与约束求解。

## 7. 数智员工（AI Agent · CLI · opencode）

在排产内核之上封装了一个可自动「排班排产、控制产能、优化生产链路」的数智员工，三层能力共用同一份**工具注册表**（`app/agent/tools.py`，15 个工具：排产/主数据/交期/三级预警/风险雷达/KPI/报工/事件/产能/OEE/派工/策略）：

- **前端工作台**（`frontend/src/agent/`，独立全屏三栏页 `/agent`，仅 admin / planner）：左栏会话与工具箱，中栏对话，右栏执行轨迹 + 产出卡片；入口是菜单「数智员工」、顶栏按钮或 `Ctrl+K`。直接下达「排产 / 查交期 / 报工 / 登记异常」等指令组织生产，多轮会话连续。后端走 `POST /api/ai/agent/chat/stream`（SSE **流式输出**）：正文边生成边渲染，工具调用以芯片实时出现，生成中可随时停止，输入框可切换对话引擎。
  - **@ 引用上下文**：输入框「+」把订单 / 设备 / 人员 / 当前版本挂到这一轮提问上，芯片随消息一起发给模型并落库。
  - **权限模式**：默认只读（只能查询与分析），需要排产、报工、登记异常时切到「可执行」；只读时模型拿不到写工具，强行调用也不会落库。
  - **自动巡检**：按计划时间自动跑只读检查（预警、雷达、产能、可行性、KPI、派工、OEE、策略），不调大模型、不改数据，结果压成摘要卡，可一键在对话中追问。
- **会话历史**（`app/agent/history.py` + `chat_sessions` / `chat_messages`）：每轮对话自动落库、按账号隔离；工作台左栏可列出、还原、续接与删除会话，还原时连推理链、工具调用与轨迹一起回来。
- **多 API 源与路由**（`app/ai/config_store.py`）：配置页可维护多套连接参数，填完点「确定」即生效；「设为主用」一键切换，主用不可用时自动切备用（流式过程会提示切换）；旧 `llm` 结构保留并镜像当前主用源。
- **流式事件协议**（`app/agent/events.py`，前后端单一事实源）：`start` / `status` / `reasoning` / `delta` / `tool` / `error` / `done`；两个引擎都归一化成这套事件，前端只认事件不认引擎。
- **内置智能体循环**（`app/agent/loop.py`，默认引擎）：OpenAI 工具调用协议 + `stream=true`，正文按 token 增量吐出；网关不支持流式时自动回退到一次性调用。`POST /api/ai/run` 是一次性返回版本。
- **opencode 落地**（`app/agent/opencode_http.py` + `opencode_client.py` + `mcp_server.py` + `opencode.json` + `AGENTS.md`）：优先拉起 `opencode serve`，用 HTTP API 发提示词、订阅 `/event` 事件流，`message.part.delta` 即 **token 级增量**，多轮 `session_id` 连续；服务端不可用时回退 `opencode run --auto --format json` 子进程（片段级）。同一套工具以 MCP（Model Context Protocol）暴露给 opencode（本地 stdio）。`opencode.json` 用 `@ai-sdk/openai-compatible` 接任意 OpenAI 兼容大模型，`permission` 收紧为只读 + 排产工具。
- **引擎选择**（`app/agent/stream.py`）：`engine=auto|local|opencode`，默认自动（优先内置循环，opencode 不可用时降级）；未配置 `LLM_API_KEY` 时走规则兜底，返回配置指引 + 确定性指令解析。
- **CLI 控制系统**（`python -m app.cli`）：终端直接驱动排产内核，无需起 Web 服务。`solve` / `master` / `feasibility` / `warnings` / `radar` / `kpi` / `schedule` / `versions` / `diff` / `report` / `event` / `capacity` / `oee` / `dispatch` / `advice`，以及 `config get/set/test`、`agent ask` / `agent opencode` / `agent export-opencode` / `agent tools`。
- **前端配置页**（`/ai`，仅 admin）：一键配置 LLM（base_url / api_key / 模型 / 温度 / 超时）、工具开关、opencode，含「测试连接」「试运行」「生成 opencode.json」。

```bash
# CLI 快速上手
python -m app.cli init                       # 灌入演示数据
python -m app.cli solve --strategy auto      # 排产
python -m app.cli warnings                   # 三级预警
python -m app.cli config set --api-key sk-xxx --model deepseek-chat
python -m app.cli config test                # 测连通
python -m app.cli agent ask "现在最该担心哪张订单？"
python -m app.cli agent opencode "帮我排一次产"   # 交给 opencode
```

> 配置持久化在 `data/ai_config.json`（gitignore）；API Key 读取时打码，写入仅 admin 角色。未配置密钥时，所有结论回退到确定性规则，与 LLM 解耦。

## 8. 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/master` | 产品/工艺/设备/人员/订单主数据 |
| POST | `/api/orders` | 新建订单 |
| PATCH | `/api/orders/{code}` | 调整数量、交期、优先级 |
| POST | `/api/schedule/solve` | 排产（`strategy=auto/balanced/due_date/efficiency/changeover`） |
| GET | `/api/schedule/current` | 当前版本 + 工序任务 + 进度 |
| GET | `/api/schedule/versions` | 历史版本 |
| GET | `/api/schedule/diff?base=&target=` | 版本差异（改期/换机/增删） |
| POST | `/api/events` | 登记故障/缺勤等事件并触发重排 |
| POST | `/api/progress/report` | 工序报工（良品/报废/实际工时） |
| GET | `/api/feasibility` | 交期可行性测算（无限产能 + 超载工序热力图） |
| GET | `/api/warnings` | 三级交期预警（红/黄/橙） |
| GET | `/api/excel/export` | 导出在制订单（.xlsx） |
| POST | `/api/excel/import` | 导入订单（Excel/CSV，含生产编号自动生成） |
| GET | `/api/kpi` | 交期、拖期、利用率、进度 |
| GET | `/api/ai/advice` | AI 策略建议 |
| GET | `/api/ai/radar` | 交付风险雷达 |
| GET/PUT | `/api/ai/config` | 数智员工配置（多 API 源 + 路由 + 智能体 + 工具开关，读取时密钥打码，写入仅 admin） |
| POST | `/api/ai/config/test` | 测试 LLM 连通性（可指定某个源或未保存的连接参数） |
| POST | `/api/ai/sources/{id}/activate` | 一键切换主用 API 源 |
| GET | `/api/ai/tools` | 数智员工工具列表 |
| POST | `/api/ai/run` | 运行内置智能体（一次性返回） |
| POST | `/api/ai/agent/chat` | 数智员工对话（一次性返回，多轮 `session_id` 连续） |
| POST | `/api/ai/agent/chat/stream` | 数智员工**流式对话**（SSE，`engine` 取 auto / local / opencode，传 `chat_id` 续接历史会话） |
| GET/DELETE | `/api/ai/chat/sessions` · `/api/ai/chat/sessions/{id}` | 会话历史列表 / 详情 / 删除（按账号隔离） |
| POST | `/api/ai/opencode/export` | 生成 opencode.json + AGENTS.md |
| POST | `/api/ai/chat` | 自然语言调度指令（确定性解析） |
| POST | `/api/auth/login` | 登录换取 JWT（失败 5 次锁定 60 秒） |
| GET | `/api/auth/me` | 当前账号信息 |
| POST | `/api/auth/change-password` | 修改口令（初始口令强制提示） |
| GET/POST | `/api/users` | 账号列表 / 新建账号（仅 admin） |
| POST | `/api/plan/{id}/submit·approve·reject·publish·rollback` | 计划状态机：提交、审批、驳回、发布、回滚 |
| GET | `/api/plan/state` | 当前版本状态与审批轨迹 |
| GET | `/api/dispatch?day=` | 当日派工单（含换型、冻结标识） |
| GET | `/api/oee` | 设备与整体 OEE（可用率/性能率/良品率） |
| GET | `/api/capacity?days=7` | 未来产能负荷预测 |
| GET | `/api/audits` | 审计流水 |
| GET | `/healthz` `/readyz` `/metrics` | 健康检查、就绪检查、Prometheus 指标 |

示例：

```bash
# 数智员工流式对话（SSE：start / status / delta / tool / done 逐条推送）
curl -N -X POST localhost:8000/api/ai/agent/chat/stream -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer <JWT>' \
  -d '{"message":"现在最该担心哪张订单？帮我用交期优先排一次产","engine":"auto"}'

# 确定性自然语言调度（无需大模型）
curl -X POST localhost:8000/api/ai/chat -H 'Content-Type: application/json' \
  -d '{"message":"CNC-M03 故障停机 4 小时，重新排产"}'
```

## 9. 目录结构

```
precision-ai-aps/
├── app/
│   ├── main.py              # FastAPI 入口 + 鉴权/日志/健康检查/静态看板
│   ├── security.py          # PBKDF2 口令、JWT、角色依赖、初始管理员
│   ├── ops.py               # 审计、计划状态机、回滚、派工、OEE、产能
│   ├── models.py            # 主数据/版本/报工/事件
│   ├── models_ext.py        # 账号、审计、审批表
│   ├── services.py          # 建 Problem、求解、落版本、版本差异、三段冻结
│   ├── feasibility.py       # 交期可行性测算（无限产能）
│   ├── excel_io.py          # Excel 导入/导出 + 生产编号生成
│   ├── seed.py              # 一木乐业演示车间（34 台设备 + 1 质检工位 / 32 人）
│   ├── cli.py               # 数智员工 CLI 控制系统（python -m app.cli）
│   ├── engine/              # 日历、领域模型、CP-SAT、启发式、指标
│   ├── ai/                  # 策略推荐、风险雷达与三级预警、指令解析、LLM、配置存储
│   ├── agent/               # 数智员工：工具注册表/流式事件协议/智能体循环/引擎编排/MCP 桥接/opencode
│   ├── api/routes.py        # 排产/主数据/报工/可行性/预警/Excel 接口
│   ├── api/pro.py           # 鉴权、账号、计划治理、派工/OEE/审计接口
│   ├── api/agent.py         # AI 配置读写、连接测试、智能体运行接口
│   └── static/              # 前端构建产物（由 frontend/ 生成，FastAPI 托管）
├── frontend/                # Vue3 + Vite + Pinia + UnoCSS + ECharts 前端源码
├── docs/                    # 调研、现场流程、架构、AI 设计、部署
├── scripts/demo.py          # 命令行演示
└── tests/                   # 引擎/API/AI 测试
```

## 10. 与同类开源项目的关系

截至 2026-11-27，GitHub 上与本题最接近的项目分为三类（完整对比见 [docs/01-开源调研.md](docs/01-开源调研.md)）：

- **开源 MES**（[ricefishtech/industry4.0-mes](https://github.com/ricefishtech/industry4.0-mes) 519★、[metaxk-company/free-mes](https://github.com/metaxk-company/free-mes) 457★、[Mes-Open/OpenMes](https://github.com/Mes-Open/OpenMes) 209★）：强在工单、报工、追溯、OEE，但排产多为手工或简单规则；
- **APS / 排程引擎**（[frePPLe/frepple](https://github.com/frePPLe/frepple) 787★、[shuiping150/APS](https://github.com/shuiping150/APS) 158★、[PyJobShop](https://github.com/PyJobShop/PyJobShop) 181★）：算法强，但普遍缺少“人员技能矩阵 + 中文自然语言调度 + 现场事件闭环”；
- **国产开源排产**（iSuperAps，25★；JVS-APS，Gitee）：有遗传算法/配置化建模，但私有化部署与二次开发门槛较高。

本项目的取舍：**不做全量 MES**，把资源集中在“可解释的智能排产与进度管控”这一层；复用 OR-Tools 的 CP-SAT 作为求解内核，把工程价值放在数据建模、AI 决策封装、动态重排与看板上。

## 11. 落地路线

1. **主数据清洗**（1–2 周）：产品工艺路线、工时定额、设备精度等级、人员技能矩阵、班次与日历；
2. **影子运行**（2–4 周）：系统排产，计划员人工排产，双轨对比拖期率与设备利用率；
3. **切换与考核**（1 个月）：按期率、在制周期、换型次数、报工及时率纳入班组考核；
4. **扩展**：对接 ERP 订单、MES 报工、设备数采（OEE/状态），把事件从“手工登记”升级为“自动触发”。

## 12. 路线图

- [x] 计划治理：提交—审批—发布—回滚 + 全量审计（v1.1）
- [x] 派工单、OEE、7 天产能负荷、冻结窗口（v1.1）
- [x] PostgreSQL、容器化、CI 与健康检查（v1.1）
- [x] 设备优先等级与补位、一人多机看管比、双口径交期、三段冻结（v2）
- [x] 交期可行性测算、三级预警、Excel 导入导出与生产编号、车间电子屏、工位报工即采工时（v2）
- [ ] 换型时间序列相关（sequence-dependent setup）与成组技术
- [ ] 订单拆批、替代设备/替代工艺与物料齐套约束（细化为齐套清单）
- [ ] 扫码报工与设备数采（OPC UA / MQTT），OEE 改用实际节拍
- [ ] 多车间/外协联合排产与多工厂产能协同
- [ ] 与 ERPNext / 用友 / 金蝶订单与工单接口

## 13. 许可

MIT License，见 [LICENSE](LICENSE)。
