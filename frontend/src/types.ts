// 与后端 app/models.py / services.py 返回结构对应的前端类型（宽松建模，复杂指标用 any 兜底）

export interface User {
  username: string
  full_name: string
  role: string // admin / planner / operator / viewer
  active: boolean
  must_change_password: boolean
  last_login: string | null
}

export interface Machine {
  code: string
  name: string
  machine_type: string
  axis_type: string
  workshop: string
  brand: string
  model: string
  travel: string
  accuracy: string
  precision_grade: number
  status: string
  efficiency: number
  capabilities: Record<string, number>
}

export interface Worker {
  code: string
  name: string
  level: number
  skills: Record<string, number>
  workshop: string
  shift_group: string
  machines_per_person: number
  active: boolean
  shift?: string
}

export interface Routing {
  seq: number
  name: string
  process_type: string
  std_minutes: number
  setup_minutes: number
  first_article_minutes: number
  required_level: number
  machine_type: string
  min_precision: number
  is_outsourced: boolean
}

export interface Product {
  code: string
  name: string
  material: string
  tolerance_um: number
  family: string
  drawing_no: string
  routings: Routing[]
}

export interface Order {
  id: number
  code: string
  production_no: string
  customer_order_no: string
  product_code: string
  product_name: string
  part_no: string
  drawing_no: string
  qty: number
  due_date: string
  planned_due_date: string | null
  material_ready_at: string | null
  priority: number
  customer: string
  status: string
  wip_status: string
  release_at: string
}

export interface Master {
  machines: Machine[]
  workers: Worker[]
  products: Product[]
  orders: Order[]
}

export interface Assignment {
  id: number
  task_key: string
  production_no: string
  order_code: string
  product_code: string
  seq: number
  op_name: string
  process_type: string
  machine_code: string
  operator_code: string
  start: string
  end: string
  quantity: number
  priority: number
  status: string // planned / doing / done
  frozen: boolean
  good_qty: number
  scrap_qty: number
  actual_minutes: number
  actual_start: string | null
  actual_end: string | null
}

export interface Kpis {
  orders_total: number
  orders_on_time: number
  orders_late: number
  on_time_rate: number
  avg_tardiness_min: number
  max_tardiness_min: number
  makespan_min: number
  makespan_hours: number
  makespan_calendar_hours?: number
  scheduled_tasks: number
  total_tasks: number
  utilization: Record<string, number>
  operator_utilization: Record<string, number>
  bottleneck: { code: string; utilization: number }
  plan_start?: string
  plan_end?: string
  [k: string]: any
}

export interface VersionMeta {
  id: number
  created_at: string
  strategy: string
  solver: string
  status: string
  solve_seconds: number
  horizon_start: string
  metrics: { kpis: Kpis; orders: any[]; tardy_orders: any[]; warnings: string[]; [k: string]: any }
  objective: Record<string, any>
  note: string
  parent_id: number | null
}

export interface Progress {
  tasks_total: number
  tasks_done: number
  tasks_doing: number
  progress_rate: number
  good_qty: number
  scrap_qty: number
  scrap_rate: number
}

export interface CurrentSchedule {
  version: VersionMeta
  assignments: Assignment[]
  progress: Progress
}

export interface Advice {
  strategy: string
  label: string
  description: string
  weights: Record<string, number>
  confidence: number
  rationale: string
  factors: { name: string; value: string; score: number; reading: string }[]
  preview: Record<string, any>
  alternatives: { strategy: string; label: string; when: string }[]
  current?: { strategy: string; kpis: Kpis }
  llm_enabled: boolean
}

export interface RadarRisk {
  order_id: number
  order_code: string
  product?: string
  qty?: number
  due?: string
  planned_due?: string
  planned_end?: string
  slack_days?: number
  slack_planned_days?: number
  level: string // 高 / 中 / 低
  warn_level?: string // 红 / 黄 / 橙 / —
  reason: string
  dominant_resource?: string
  dominant_minutes?: number
}

export interface Radar {
  risks: RadarRisk[]
  bottleneck: { code: string; utilization: number; queue_hours: number; level: string }[]
  skill_gaps: { process_type: string; order_code: string; note: string }[]
  suggestions: string[]
}

export interface WarningItem {
  production_no: string
  customer_order_no: string
  product: string
  qty: number
  due: string
  planned_due: string | null
  days_left: number
  priority: number
  customer: string
  reason: string
}

export interface Warnings {
  generated_at: string
  red: WarningItem[]
  yellow: WarningItem[]
  orange: WarningItem[]
  summary: { red: number; yellow: number; orange: number }
}

export interface Feasibility {
  generated_at: string
  horizon_days: number
  orders: {
    production_no: string
    product: string
    qty: number
    due: string
    planned_due: string | null
    theoretical_finish: string
    slack_minutes: number
    feasible: boolean
  }[]
  summary: { orders_total: number; feasible: number; infeasible: number; on_time_rate: number }
  load_heatmap: { process_type: string; label: string; utilization: number; level: string }[]
}

export interface AiSource {
  id: string
  name: string
  base_url: string
  api_key: string
  api_key_set?: boolean
  model: string
  temperature: number
  timeout: number
  enabled: boolean
}

export interface AiRouting {
  active: string
  fallback: string[]
  failover: boolean
}

export interface AiConfig {
  llm: {
    base_url: string
    api_key: string
    model: string
    temperature: number
    timeout: number
    api_key_set?: boolean
  }
  sources: AiSource[]
  routing: AiRouting
  agent: { enabled: boolean; max_rounds: number; system_prompt: string }
  opencode: { enabled: boolean; command: string }
  tools: Record<string, boolean>
}

export interface ChatSessionItem {
  id: number
  title: string
  engine: string
  messages: number
  created_at: string
  updated_at: string
  preview: string
}

export interface ChatMessageItem {
  id: number
  role: 'user' | 'assistant'
  content: string
  reasoning: string
  tools: Array<{ name: string; label: string; state: string; ok?: boolean; ms?: number; summary?: string; args?: Record<string, any> }>
  error: string
  engine: string
  seconds: number
  created_at: string
}

export interface AgentTool {
  name: string
  description: string
  category: string
  read_only: boolean
  enabled: boolean
}

// ---- 技能库 ----

export interface AgentSkill {
  id: number
  name: string
  title: string
  description: string
  instructions: string
  category: string
  source: 'created' | 'imported'
  enabled: boolean
  created_by: string
  created_at: string | null
  updated_at: string | null
}

// ---- 自动巡检 ----

export interface AutomationKind {
  key: string
  label: string
  description: string
  icon: string
}

export interface AutomationItem {
  id: number
  name: string
  kind: string
  label: string
  time_of_day: string
  weekdays: number[]
  enabled: boolean
  next_run_at: string | null
  last_run_at: string | null
  last_status: string
  last_summary: string
  created_at: string
}

/** 巡检摘要卡：前后端统一的结构化产出 */
export interface Digest {
  ok?: boolean
  kind: string
  title: string
  tone: 'ok' | 'warn' | 'bad' | 'info' | 'mute'
  headline: string
  metrics: Array<{ label: string; value: string; tone: string }>
  table: { columns: string[]; rows: string[][]; truncated: number }
  items: string[]
  followup: string
  generated_at: string
}

export interface AutomationRun {
  id: number
  automation_id: number
  ran_at: string
  trigger: string
  status: string
  summary: string
  digest: Digest
}
