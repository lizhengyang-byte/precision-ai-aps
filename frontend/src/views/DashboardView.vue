<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useDataStore } from '../stores/data'
import { useAuthStore } from '../stores/auth'
import { fmt, pct, num } from '../utils'
import type { Assignment, Kpis, Progress } from '../types'
import GanttChart from '../components/GanttChart.vue'
import RiskRadar from '../components/RiskRadar.vue'
import StrategyPanel from '../components/StrategyPanel.vue'
import AiChat from '../components/AiChat.vue'
import ReportModal from '../components/ReportModal.vue'
import Pill from '../components/Pill.vue'
import { toast } from '../toast'
import { apiError } from '../api'

const data = useDataStore()
const auth = useAuthStore()

const strategy = ref('auto')
const activeTab = ref<'orders' | 'machines' | 'workers' | 'versions'>('orders')
const reporting = ref<Assignment | null>(null)
const diffText = ref('')

const STRATEGIES = [
  { value: 'auto', label: 'AI 自动选策略' },
  { value: 'balanced', label: '均衡排产' },
  { value: 'due_date', label: '交期优先' },
  { value: 'efficiency', label: '产能效率优先' },
  { value: 'changeover', label: '换型最少' },
]

const current = computed(() => data.current)
const version = computed(() => data.current?.version)
const assignments = computed(() => data.current?.assignments || [])
const kpis = computed(() => (version.value?.metrics?.kpis || {}) as Kpis)
const progress = computed(() => (data.current?.progress || {}) as Progress)
const machines = computed(() => data.master?.machines || [])
const workers = computed(() => data.master?.workers || [])
const orders = computed(() => data.master?.orders || [])
const versions = computed(() => data.versions || [])

const riskByCode = computed(() => {
  const m: Record<string, any> = {}
  ;(data.radar?.risks || []).forEach((r) => (m[r.order_code] = r))
  return m
})

const skillTypes = ['mill3', 'mill4', 'mill5', 'gantry', 'stringer', 'turn', 'millturn', 'grind', 'bench', 'inspect']
const SKILL_LABEL: Record<string, string> = {
  mill3: '三轴', mill4: '四轴', mill5: '五轴', gantry: '龙门', stringer: '长桁',
  turn: '车', millturn: '车铣', grind: '磨', bench: '钳', inspect: '检',
}
const workshops = computed(() => {
  const seen: string[] = []
  machines.value.forEach((m) => {
    if (m.workshop && !seen.includes(m.workshop)) seen.push(m.workshop)
  })
  return seen
})
const warnings = computed(() => data.warnings)
const feasibility = computed(() => data.feasibility)

const skillCoverage = computed(() => {
  const c: Record<string, number> = {}
  skillTypes.forEach((t) => (c[t] = workers.value.filter((w) => (w.skills || {})[t] >= 3).length))
  return c
})

interface Kpi { label: string; value: string; sub: string; tone: string }

const kpiCards = computed<Kpi[]>(() => {
  const k = kpis.value
  const p = progress.value
  const onTime = k.on_time_rate ?? 0
  const otTone = onTime >= 0.95 ? 'ok' : onTime >= 0.8 ? 'warn' : 'bad'
  const lateTone = (k.orders_late || 0) ? 'bad' : 'ok'
  return [
    { label: '交期达成率', value: pct(onTime), sub: `${k.orders_on_time || 0}/${k.orders_total || 0} 张订单按期`, tone: otTone },
    { label: '拖期订单', value: `${k.orders_late || 0} 单`, sub: `平均拖期 ${num((k.avg_tardiness_min || 0) / 60, 1)} h`, tone: lateTone },
    { label: '计划完工跨度', value: `${num(k.makespan_hours, 1)} h`, sub: `瓶颈 ${k.bottleneck?.code || '-'} ${pct(k.bottleneck?.utilization)}`, tone: '' },
    { label: '任务完成率', value: pct(p.progress_rate), sub: `${p.tasks_done || 0}/${p.tasks_total || 0} 道工序完工`, tone: '' },
    { label: '良品产出', value: `${p.good_qty || 0} 件`, sub: `报废 ${p.scrap_qty || 0} 件 · ${pct(p.scrap_rate)}`, tone: '' },
    { label: '求解方式', value: (version.value?.solver || '-').toUpperCase(), sub: `策略 ${version.value?.strategy || '-'} · ${num(version.value?.solve_seconds, 1)}s`, tone: '' },
  ]
})

const versionBadge = computed(() => {
  const v = version.value
  if (!v?.id) return '等待排产'
  return `版本 #${v.id} · ${v.strategy} · ${v.solver} · ${num(v.solve_seconds, 1)}s`
})

function taskTone(a: Assignment) {
  return a.status === 'done' ? 'ok' : a.status === 'doing' ? 'info' : 'mute'
}
function taskLabel(a: Assignment) {
  return a.status === 'done' ? '已完工' : a.status === 'doing' ? '执行中' : '已排产'
}
function riskTone(level: string) {
  return level === '高' ? 'bad' : level === '中' ? 'warn' : level === '低' ? 'ok' : 'mute'
}

async function solve() {
  try {
    const r = await data.solve(strategy.value)
    toast(`排产完成：版本 #${r.id}，按期率 ${pct(r.metrics?.kpis?.on_time_rate)}，拖期 ${r.metrics?.kpis?.orders_late} 单`, 'success')
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

async function showDiff(v: any) {
  if (!v.parent_id) return
  try {
    const d = await data.diff(v.parent_id, v.id)
    diffText.value = `版本 #${d.base} → #${d.target}：${d.summary.changed} 道工序改期/换机，${d.summary.added} 道新增，${d.summary.removed} 道移出，${d.summary.kept} 道不变。` +
      (d.changed || []).slice(0, 4).map((c: any) => `\n· ${c.order_code} ${c.op_name}：${c.before.machine}/${c.before.start.slice(5, 16)} → ${c.after.machine}/${c.after.start.slice(5, 16)}`).join('')
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

function onReport(id: number) {
  const a = assignments.value.find((x) => x.id === id)
  if (a) reporting.value = a
}

function plannedEnd(code: string): string {
  const mine = assignments.value.filter((a) => a.order_code === code)
  if (!mine.length) return '-'
  return fmt(mine.reduce((m, a) => (new Date(a.end) > new Date(m) ? a.end : m), mine[0].end))
}

function orderState(code: string) {
  const mine = assignments.value.filter((a) => a.order_code === code)
  if (!mine.length) return null
  return { done: mine.every((a) => a.status === 'done'), doing: mine.some((a) => a.status === 'doing') }
}

function orderTone(code: string) {
  const s = orderState(code)
  if (!s) return 'mute'
  return s.done ? 'ok' : s.doing ? 'info' : 'mute'
}

function orderLabel(code: string) {
  const s = orderState(code)
  if (!s) return '未排产'
  return s.done ? '已完工' : s.doing ? '执行中' : '已排产'
}

function planTone(status: string) {
  return status === 'published' ? 'ok' : status === 'submitted' ? 'warn' : status === 'approved' ? 'info' : status === 'rejected' ? 'bad' : 'mute'
}

onMounted(async () => {
  try {
    if (!auth.user) await auth.loadMe()
    await Promise.all([data.loadAll(), data.refreshPlanStatus()])
  } catch (e) {
    toast(apiError(e), 'error')
  }
})
</script>

<template>
  <div class="dash">
    <!-- 工具条 + 版本徽标 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <span class="version-badge">{{ versionBadge }}</span>
      </div>
      <div class="toolbar-right">
        <select v-model="strategy" class="input strategy-select">
          <option v-for="s in STRATEGIES" :key="s.value" :value="s.value">{{ s.label }}</option>
        </select>
        <button class="btn primary" :disabled="data.solving" @click="solve">
          {{ data.solving ? '求解中…' : '开始排产' }}
        </button>
      </div>
    </div>

    <!-- KPI -->
    <div class="kpis">
      <div v-for="c in kpiCards" :key="c.label" class="kpi card">
        <div class="label">{{ c.label }}</div>
        <div class="value" :class="c.tone">{{ c.value }}</div>
        <div class="sub">{{ c.sub }}</div>
      </div>
    </div>

    <!-- 三级交期预警（红/黄/橙） -->
    <section v-if="warnings" class="card warn-strip">
      <div class="warn-head">
        <h2>三级交期预警</h2>
        <span class="warn-sub">红：交期前 3 天 / 已逾期 · 黄：交期前 7 天 · 橙：齐套前 3 天未备</span>
      </div>
      <div class="warn-cols">
        <div class="warn-col">
          <div class="warn-count red">{{ warnings.summary.red }}</div>
          <div class="warn-label">红色预警</div>
          <div class="warn-list">
            <div v-for="w in warnings.red.slice(0, 4)" :key="w.production_no" class="warn-item red">
              <b>{{ w.production_no }}</b><span>{{ w.product }} × {{ w.qty }} · {{ w.reason }}</span>
            </div>
            <div v-if="!warnings.red.length" class="warn-none">无</div>
          </div>
        </div>
        <div class="warn-col">
          <div class="warn-count yellow">{{ warnings.summary.yellow }}</div>
          <div class="warn-label">黄色预警</div>
          <div class="warn-list">
            <div v-for="w in warnings.yellow.slice(0, 4)" :key="w.production_no" class="warn-item yellow">
              <b>{{ w.production_no }}</b><span>{{ w.product }} × {{ w.qty }} · {{ w.reason }}</span>
            </div>
            <div v-if="!warnings.yellow.length" class="warn-none">无</div>
          </div>
        </div>
        <div class="warn-col">
          <div class="warn-count orange">{{ warnings.summary.orange }}</div>
          <div class="warn-label">齐套预警</div>
          <div class="warn-list">
            <div v-for="w in warnings.orange.slice(0, 4)" :key="w.production_no" class="warn-item orange">
              <b>{{ w.production_no }}</b><span>{{ w.product }} × {{ w.qty }} · {{ w.reason }}</span>
            </div>
            <div v-if="!warnings.orange.length" class="warn-none">无</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 主区：甘特 + AI 列 -->
    <div class="main-grid">
      <section class="card gantt-card">
        <div class="card-head">
          <h2>设备甘特图</h2>
          <div class="legend">
            <span><i style="background:#f26b6b"></i>加急</span>
            <span><i style="background:#f5b544"></i>常规</span>
            <span><i style="background:#4f8cff"></i>低优先</span>
            <span><i style="background:#22d3ee"></i>执行中</span>
            <span><i style="background:#34d399"></i>已完工</span>
          </div>
        </div>
        <div class="gantt-body">
          <GanttChart :assignments="assignments" :machines="machines" :orders="orders" @report="onReport" />
        </div>
        <div class="hint">点击工序条可直接报工 · 滚轮缩放 · 拖拽平移</div>
      </section>

      <aside class="ai-col">
        <div class="card ai-panel"><StrategyPanel :advice="data.advice" :llm-enabled="!!data.advice?.llm_enabled" @adopt="solve" /></div>
        <div class="card ai-panel"><RiskRadar :radar="data.radar" /></div>
        <div class="card ai-panel"><AiChat @changed="data.refresh()" /></div>
      </aside>
    </div>

    <!-- 明细 Tab -->
    <section class="card tabs-card">
      <div class="tabs">
        <button v-for="t in (['orders', 'machines', 'workers', 'versions'] as const)" :key="t" :class="{ active: activeTab === t }" @click="activeTab = t">
          {{ { orders: '订单与交付', machines: '设备台账', workers: '技能矩阵', versions: '排产版本' }[t] }}
        </button>
      </div>

      <div v-show="activeTab === 'orders'" class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>生产编号</th><th>产品</th><th>数量</th><th>客户</th><th>要求交期</th><th>内部承诺</th><th>计划完工</th><th>状态</th><th>交付风险</th></tr></thead>
          <tbody>
            <tr v-for="o in orders" :key="o.code">
              <td class="code">{{ o.code }}</td>
              <td>{{ o.product_code }} {{ o.product_name }}</td>
              <td class="num">{{ o.qty }}</td>
              <td>{{ o.customer }}</td>
              <td>{{ fmt(o.due_date) }}</td>
              <td>{{ o.planned_due_date ? fmt(o.planned_due_date) : '—' }}</td>
              <td>{{ plannedEnd(o.code) }}</td>
              <td><Pill :tone="orderTone(o.code)">{{ orderLabel(o.code) }}</Pill></td>
              <td><Pill :tone="riskTone(riskByCode[o.code]?.level)">{{ riskByCode[o.code] ? riskByCode[o.code].level + ' · ' + riskByCode[o.code].reason : '未排产' }}</Pill></td>
            </tr>
            <tr v-if="!orders.length"><td colspan="9" class="empty">暂无订单</td></tr>
          </tbody>
        </table>
      </div>

      <div v-show="activeTab === 'machines'" class="tbl-wrap">
        <template v-for="ws in workshops" :key="ws">
          <div class="ws-title">{{ ws }}车间</div>
          <table class="tbl">
            <thead><tr><th>设备</th><th>名称</th><th>轴型</th><th>型号</th><th>精度</th><th>状态</th><th>利用率</th></tr></thead>
            <tbody>
              <tr v-for="m in machines.filter((x) => x.workshop === ws)" :key="m.code">
                <td class="code">{{ m.code }}</td>
                <td>{{ m.name }}</td>
                <td><Pill :tone="'info'">{{ m.axis_type }}</Pill></td>
                <td>{{ m.model }}</td>
                <td>{{ '★'.repeat(m.precision_grade) }}</td>
                <td><Pill :tone="m.status === 'running' ? 'ok' : m.status === 'down' ? 'bad' : 'warn'">{{ m.status }}</Pill></td>
                <td class="num">{{ pct(kpis.utilization?.[m.code]) }}</td>
              </tr>
            </tbody>
          </table>
        </template>
        <table v-if="!workshops.length" class="tbl">
          <thead><tr><th>设备</th><th>名称</th><th>轴型</th><th>精度</th><th>状态</th><th>利用率</th></tr></thead>
          <tbody>
            <tr v-for="m in machines" :key="m.code">
              <td class="code">{{ m.code }}</td>
              <td>{{ m.name }}</td>
              <td>{{ m.axis_type || m.machine_type }}</td>
              <td>{{ '★'.repeat(m.precision_grade) }}</td>
              <td><Pill :tone="m.status === 'running' ? 'ok' : m.status === 'down' ? 'bad' : 'warn'">{{ m.status }}</Pill></td>
              <td class="num">{{ pct(kpis.utilization?.[m.code]) }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-show="activeTab === 'workers'" class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>人员</th><th>车间</th><th>等级</th><th>看管比</th><th v-for="t in skillTypes" :key="t">{{ SKILL_LABEL[t] || t }}</th></tr></thead>
          <tbody>
            <tr v-for="w in workers" :key="w.code">
              <td>{{ w.name }} <span class="wcode">({{ w.code }})</span></td>
              <td>{{ w.workshop || '—' }}</td>
              <td>L{{ w.level }}</td>
              <td class="num">{{ w.machines_per_person }} 台</td>
              <td v-for="t in skillTypes" :key="t">
                <span class="skill" :class="{ hi: (w.skills || {})[t] }">{{ (w.skills || {})[t] ? 'L' + (w.skills || {})[t] : '—' }}</span>
              </td>
            </tr>
          </tbody>
        </table>
        <div class="diff-box">技能覆盖（≥L3）：{{ skillTypes.map((t) => `${SKILL_LABEL[t] || t} ${skillCoverage[t]} 人`).join(' · ') }}</div>
      </div>

      <div v-show="activeTab === 'versions'" class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>版本</th><th>时间</th><th>策略</th><th>求解器</th><th>状态</th><th>按期率</th><th>拖期</th><th>耗时</th><th>说明</th><th></th></tr></thead>
          <tbody>
            <tr v-for="v in versions" :key="v.id">
              <td class="code">#{{ v.id }}</td>
              <td>{{ fmt(v.created_at) }}</td>
              <td>{{ v.strategy }}</td>
              <td>{{ v.solver }}</td>
              <td><Pill :tone="planTone(v.status)">{{ v.status }}</Pill></td>
              <td class="num">{{ pct(v.metrics?.kpis?.on_time_rate) }}</td>
              <td class="num">{{ v.metrics?.kpis?.orders_late ?? '-' }}</td>
              <td class="num">{{ num(v.solve_seconds, 1) }}s</td>
              <td>{{ v.note || '-' }}</td>
              <td><button v-if="v.parent_id" class="btn ghost sm" @click="showDiff(v)">对比上一版</button></td>
            </tr>
            <tr v-if="!versions.length"><td colspan="10" class="empty">暂无版本</td></tr>
          </tbody>
        </table>
        <div v-if="diffText" class="diff-box">{{ diffText }}</div>
      </div>
    </section>

    <ReportModal :assignment="reporting" @close="reporting = null" @saved="data.refresh()" />
  </div>
</template>

<style scoped>
.dash { display: flex; flex-direction: column; gap: 16px; }

.toolbar { display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap; }
.version-badge {
  display: inline-flex; align-items: center; gap: 9px; font-size: 12px; color: var(--text-3);
  padding: 7px 13px; border: 1px solid var(--line); border-radius: 999px; background: var(--panel);
}
.version-badge::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--ok); box-shadow: 0 0 0 3px color-mix(in srgb, var(--ok) 22%, transparent); }
.toolbar-right { display: flex; gap: 10px; align-items: center; }
.strategy-select { width: 180px; }

.kpis { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; }
.kpi {
  position: relative; padding: 16px; border-radius: var(--radius); overflow: hidden;
  transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
}
.kpi::before { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, var(--accent-wash), transparent 60%); opacity: 0; transition: opacity 0.18s ease; }
.kpi:hover { transform: translateY(-2px); border-color: var(--line-strong); box-shadow: var(--shadow-pop); }
.kpi:hover::before { opacity: 1; }
.kpi > * { position: relative; }
.kpi .label { color: var(--text-3); font-size: 12px; }
.kpi .value { font-size: 26px; font-weight: 700; margin: 9px 0 5px; letter-spacing: 0.2px; font-variant-numeric: tabular-nums; color: var(--text-bright); }
.kpi .value.ok { color: var(--ok); } .kpi .value.warn { color: var(--warn); } .kpi .value.bad { color: var(--bad); }
.kpi .sub { color: var(--text-4); font-size: 11px; }

.warn-strip { padding: 15px 18px 16px; }
.warn-head { display: flex; align-items: baseline; gap: 12px; flex-wrap: wrap; margin-bottom: 12px; }
.warn-head h2 { margin: 0; font-size: 15px; font-weight: 650; color: var(--text-bright); }
.warn-sub { color: var(--text-4); font-size: 11px; }
.warn-cols { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.warn-col { background: var(--deep); border: 1px solid var(--line-soft); border-radius: 11px; padding: 12px 14px; }
.warn-count { font-size: 26px; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1.1; }
.warn-count.red { color: var(--bad); } .warn-count.yellow { color: var(--warn); } .warn-count.orange { color: var(--orange); }
.warn-label { font-size: 11px; color: var(--text-3); margin: 4px 0 8px; }
.warn-list { display: flex; flex-direction: column; gap: 5px; }
.warn-item { display: flex; gap: 8px; font-size: 11px; align-items: baseline; color: var(--text-3); }
.warn-item b { color: var(--text-bright); flex: none; }
.warn-item span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.warn-item.red b { color: var(--bad-soft); } .warn-item.yellow b { color: var(--warn-soft); } .warn-item.orange b { color: var(--orange-soft); }
.warn-none { color: var(--text-4); font-size: 11px; }
.ws-title { font-size: 11px; color: var(--text-3); font-weight: 600; letter-spacing: 0.4px; margin: 10px 0 4px; padding-left: 2px; }

.main-grid { display: grid; grid-template-columns: minmax(0, 1fr) 360px; gap: 16px; align-items: start; }
.gantt-card { min-width: 0; }
.gantt-body { padding: 6px 8px 2px; }
.hint { padding: 0 18px 14px; color: var(--text-4); font-size: 11px; }
.legend { display: flex; flex-wrap: wrap; gap: 10px; color: var(--text-3); font-size: 11px; }
.legend span { display: inline-flex; align-items: center; gap: 5px; }
.legend i { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }

.ai-col { display: flex; flex-direction: column; gap: 16px; }
.ai-panel { padding: 16px 18px; }

.tabs-card { overflow: hidden; }
.tabs { display: flex; gap: 4px; padding: 10px 14px 0; border-bottom: 1px solid var(--line-soft); }
.tabs button { background: transparent; border: none; border-bottom: 2px solid transparent; color: var(--text-3); padding: 9px 13px; font: inherit; font-size: 12px; cursor: pointer; transition: color 0.15s ease, border-color 0.15s ease; }
.tabs button:hover { color: var(--text-2); }
.tabs button.active { color: var(--text-bright); border-bottom-color: var(--accent); font-weight: 600; }
.tbl-wrap { padding: 12px 16px 16px; }

.code { color: var(--code); font-weight: 600; }
.wcode { color: var(--text-4); font-size: 11px; }
.empty { text-align: center; color: var(--text-4); padding: 22px 0 !important; }
.skill { display: inline-block; min-width: 30px; text-align: center; padding: 2px 7px; border-radius: 6px; font-size: 10px; color: var(--text-4); background: var(--deep); border: 1px solid var(--line-soft); }
.skill.hi { color: var(--code); background: var(--accent-wash); border-color: var(--accent-ring); }
.diff-box { margin-top: 12px; padding: 11px 13px; background: var(--deep); border: 1px dashed var(--line-strong); border-radius: 9px; color: var(--text-3); font-size: 11px; line-height: 1.7; white-space: pre-wrap; }

@media (max-width: 1280px) {
  .kpis { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .main-grid { grid-template-columns: 1fr; }
}
@media (max-width: 760px) {
  .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .warn-cols { grid-template-columns: 1fr; }
  .strategy-select { width: 140px; }
}
</style>
