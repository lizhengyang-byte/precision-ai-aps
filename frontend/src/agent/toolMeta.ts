// 工具的中文标签与示例指令（与后端 app/agent/events.py 的 TOOL_LABELS 保持一致）

export const TOOL_LABELS: Record<string, string> = {
  solve_schedule: '执行排产',
  get_master_data: '读取主数据',
  get_feasibility: '交期可行性测算',
  get_warnings: '扫描三级预警',
  get_risk_radar: '交付风险雷达',
  get_kpi: '读取 KPI',
  get_current_schedule: '读取当前排产',
  get_versions: '读取历史版本',
  diff_versions: '对比版本差异',
  report_progress: '工序报工',
  register_event: '登记异常',
  get_capacity: '产能负荷预测',
  get_oee: '计算 OEE',
  get_dispatch: '生成派工单',
  get_strategy_advice: '策略推荐',
  create_skill: '新建技能',
  list_skills: '读取技能库',
  delete_skill: '删除技能',
}

export const TOOL_EXAMPLES: Record<string, string> = {
  solve_schedule: '用交期优先策略排一次产',
  get_master_data: '当前车间有多少台设备、多少名操作工？',
  get_feasibility: '测算一下各订单的交期可行性',
  get_warnings: '扫描一下三级交期预警',
  get_risk_radar: '交付风险雷达上哪些订单风险最高？',
  get_kpi: '当前排产版本的 KPI 怎么样？',
  get_current_schedule: '当前版本排了多少道工序？',
  get_versions: '最近有哪些排产版本？',
  diff_versions: '对比最近两个排产版本的差异',
  report_progress: '帮我给最近开工的工序报工',
  register_event: 'CNC03 故障停机 4 小时，登记并重排',
  get_capacity: '看看未来 7 天的产能负荷',
  get_oee: '整体 OEE 是多少？哪台设备最低？',
  get_dispatch: '今天的派工单有哪些？',
  get_strategy_advice: '现在适合用什么排产策略？',
  create_skill: '把「每周交期预警周报」这套方法沉淀成技能',
  list_skills: '技能库里现在有哪些可复用方法？',
  delete_skill: '删除技能 xxx',
}

export const CATEGORY_ICONS: Record<string, string> = {
  排产: 'calendar',
  主数据: 'database',
  预警: 'alert',
  报工: 'clipboard',
  异常: 'wrench',
  产能: 'gauge',
  派工: 'dispatch',
  AI: 'sparkles',
  技能: 'bolt',
}

export const toolLabel = (name: string) => TOOL_LABELS[name] || name
export const toolExample = (name: string) => TOOL_EXAMPLES[name] || ''

/** 会改动数据的工具（与后端 app/agent/tools.py 的 WRITE_TOOLS 一致） */
export const WRITE_TOOLS = new Set(['solve_schedule', 'report_progress', 'register_event', 'create_skill', 'delete_skill'])

export const STRATEGY_LABELS: Record<string, string> = {
  auto: '自动推荐',
  balanced: '均衡',
  due_date: '交期优先',
  efficiency: '效率优先',
  changeover: '成组换型',
}
export const strategyLabel = (key?: string) => (key ? STRATEGY_LABELS[key] || key : '-')
