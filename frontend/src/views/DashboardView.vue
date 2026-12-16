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
import AppIcon from '../components/common/AppIcon.vue'
import AnimatedNumber from '../components/common/AnimatedNumber.vue'
import RingProgress from '../components/common/RingProgress.vue'
import Sparkline from '../components/common/Sparkline.vue'
import { toast } from '../toast'
import { apiError } from '../api'

const data = useDataStore()
const auth = useAuthStore()

const strategy = ref('auto')
const activeTab = ref<'orders' | 'machines' | 'workers' | 'versions'>('orders')
const reporting = ref<Assignment | null>(null)
const diffText = ref('')
const keyword = ref('')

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

const skillCoverage = computed(() => {
  const c: Record<string, number> = {}
  skillTypes.forEach((t) => (c[t] = workers.value.filter((w) => (w.skills || {})[t] >= 3).length))
  return c
})

/** 历史版本的按期率序列，用于 KPI 趋势线（最近 12 个版本，由旧到新） */
const onTimeTrend = computed(() =>
  versions.value
    .slice(0, 12)
    .map((v) => v.metrics?.kpis?.on_time_rate ?? 0)
    .reverse(),
)
const lateTrend = computed(() =>
  versions.value
    .slice(0, 12)
    .map((v) => v.metrics?.kpis?.orders_late ?? 0)
    .reverse(),
)
const solveTrend = computed(() =>
  versions.value
    .slice(0, 12)
    .map((v) => v.solve_seconds ?? 0)
    .reverse(),
)

interface Kpi {
  label: string
  icon: string
  /** 数值部分走滚动动画 */
  value: number
  decimals: number
  unit: string
  prefix?: string
  sub: string
  tone: string
  ring?: number
  spark?: number[]
  sparkTone?: 'accent' | 'ok' | 'warn' | 'bad' | 'info'
}

const kpiCards = computed<Kpi[]>(() => {
  const k = kpis.value
  const p = progress.value
  const onTime = k.on_time_rate ?? 0
  const otTone = onTime >= 0.95 ? 'ok' : onTime >= 0.8 ? 'warn' : 'bad'
  const lateTone = (k.orders_late || 0) ? 'bad' : 'ok'
  const scrapTone = (p.scrap_rate || 0) > 0.05 ? 'warn' : 'ok'
  return [
    {
      label: '交期达成率', icon: 'target', value: onTime * 100, decimals: 0, unit: '%',
      sub: `${k.orders_on_time || 0}/${k.orders_total || 0} 张订单按期`, tone: otTone, ring: onTime,
      spark: onTimeTrend.value, sparkTone: otTone === 'ok' ? 'ok' : otTone === 'warn' ? 'warn' : 'bad',
    },
    {
      label: '拖期订单', icon: 'alert', value: k.orders_late || 0, decimals: 0, unit: '单',
      sub: `平均拖期 ${num((k.avg_tardiness_min || 0) / 60, 1)} h`, tone: lateTone,
      spark: lateTrend.value, sparkTone: 'bad',
    },
    {
      label: '计划完工跨度', icon: 'clock', value: k.makespan_hours || 0, decimals: 1, unit: 'h',
      sub: `瓶颈 ${k.bottleneck?.code || '-'} · 负荷 ${pct(k.bottleneck?.utilization)}`, tone: '',
    },
    {
      label: '任务完成率', icon: 'checkCircle', value: (p.progress_rate || 0) * 100, decimals: 0, unit: '%',
      sub: `${p.tasks_done || 0}/${p.tasks_total || 0} 道工序完工`, tone: '', ring: p.progress_rate || 0,
    },
    {
      label: '良品产出', icon: 'box', value: p.good_qty || 0, decimals: 0, unit: '件',
      sub: `报废 ${p.scrap_qty || 0} 件 · ${pct(p.scrap_rate)}`, tone: scrapTone,
    },
    {
      label: '求解耗时', icon: 'bolt', value: version.value?.solve_seconds || 0, decimals: 1, unit: 's',
      sub: `${(version.value?.solver || '-').toUpperCase()} · ${version.value?.strategy || '-'}`,
      tone: '', spark: solveTrend.value, sparkTone: 'info',
    },
  ]
})

const versionBadge = computed(() => {
  const v = version.value
  if (!v?.id) return '等待排产'
  return `版本 #${v.id} · ${v.strategy} · ${v.solver} · ${num(v.solve_seconds, 1)}s`
})

const planToneOf = (status: string) =>
  status === 'published' ? 'ok' : status === 'submitted' ? 'warn' : status === 'approved' ? 'info' : status === 'rejected' ? 'bad' : 'mute'

const planStatusLabel: Record<string, string> = {
  ok: '草稿', submitted: '待审批', approved: '已审批', rejected: '已驳回', published: '已发布', archived: '已归档',
}

const tabCounts = computed(() => ({
  orders: orders.value.length,
  machines: machines.value.length,
  workers: workers.value.length,
  versions: versions.value.length,
}))

/** 关键字过滤：订单 / 设备 / 人员三张表共用 */
function match(...fields: (string | number | null | undefined)[]) {
  const kw = keyword.value.trim().toLowerCase()
  if (!kw) return true
  return fields.some((f) => String(f ?? '').toLowerCase().includes(kw))
}
const filteredOrders = computed(() => orders.value.filter((o) => match(o.code, o.product_code, o.product_name, o.customer)))
const filteredMachines = computed(() => machines.value.filter((m) => match(m.code, m.name, m.workshop, m.axis_type, m.model)))
const filteredWorkers = computed(() => workers.value.filter((w) => match(w.name, w.code, w.workshop)))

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

/** 预警列表：按级别取前 4 条 */
function topWarn(list: any[]) {
  return (list || []).slice(0, 4)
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
    <div class="toolbar reveal" style="--i: 0">
      <div class="toolbar-left">
        <span class="version-badge">
          <span class="vb-dot"></span>
          <span class="vb-text">{{ versionBadge }}</span>
          <Pill :tone="planToneOf(data.planStatus)">{{ planStatusLabel[data.planStatus] || '未排产' }}</Pill>
        </span>
      </div>
      <div class="toolbar-right">
        <div class="select-wrap">
          <AppIcon name="filter" :size="14" class="select-ico" />
          <select v-model="strategy" class="input strategy-select">
            <option v-for="s in STRATEGIES" :key="s.value" :value="s.value">{{ s.label }}</option>
          </select>
        </div>
        <button class="btn primary" :disabled="data.solving" @click="solve">
          <span v-if="data.solving" class="spin"></span>
          <AppIcon v-else name="play" :size="14" />
          {{ data.solving ? '求解中…' : '开始排产' }}
        </button>
      </div>
    </div>

    <!-- KPI -->
    <div class="kpis">
      <div
        v-for="(c, i) in kpiCards"
        :key="c.label"
        class="kpi card reveal"
        :class="c.tone"
        :style="{ '--i': i + 1 }"
      >
        <div class="kpi-top">
          <span class="kpi-ico"><AppIcon :name="c.icon" :size="17" /></span>
          <span class="label">{{ c.label }}</span>
        </div>
        <div class="kpi-mid">
          <div class="value" :class="c.tone">
            <AnimatedNumber :value="c.value" :decimals="c.decimals" />
            <small>{{ c.unit }}</small>
          </div>
          <RingProgress v-if="c.ring !== undefined" :value="c.ring" :size="46" :stroke="5" :tone="(c.tone as any) || 'accent'" />
          <Sparkline v-else-if="c.spark && c.spark.length" :values="c.spark" :tone="c.sparkTone || 'accent'" :width="78" :height="28" />
        </div>
        <div class="sub">{{ c.sub }}</div>
      </div>
    </div>

    <!-- 三级交期预警（红/黄/橙） -->
    <section v-if="warnings" class="card warn-strip reveal" style="--i: 7">
      <div class="warn-head">
        <h2>三级交期预警</h2>
        <span class="warn-sub">红：交期前 3 天 / 已逾期 · 黄：交期前 7 天 · 橙：齐套前 3 天未备</span>
        <div class="warn-total">
          <Pill :tone="warnings.summary.red ? 'bad' : 'ok'">红 {{ warnings.summary.red }}</Pill>
          <Pill :tone="warnings.summary.yellow ? 'warn' : 'mute'">黄 {{ warnings.summary.yellow }}</Pill>
          <Pill :tone="warnings.summary.orange ? 'orange' : 'mute'">橙 {{ warnings.summary.orange }}</Pill>
        </div>
      </div>
      <div class="warn-cols">
        <div class="warn-col red" :class="{ zero: !warnings.red.length }">
          <div class="warn-col-head">
            <span class="warn-count red">{{ warnings.summary.red }}</span>
            <span class="warn-label">红色预警</span>
          </div>
          <div class="warn-list">
            <div v-for="w in topWarn(warnings.red)" :key="w.production_no" class="warn-item red">
              <b>{{ w.production_no }}</b><span>{{ w.product }} × {{ w.qty }} · {{ w.reason }}</span>
            </div>
            <div v-if="!warnings.red.length" class="warn-none"><AppIcon name="checkCircle" :size="14" />无红色预警</div>
          </div>
        </div>
        <div class="warn-col yellow" :class="{ zero: !warnings.yellow.length }">
          <div class="warn-col-head">
            <span class="warn-count yellow">{{ warnings.summary.yellow }}</span>
            <span class="warn-label">黄色预警</span>
          </div>
          <div class="warn-list">
            <div v-for="w in topWarn(warnings.yellow)" :key="w.production_no" class="warn-item yellow">
              <b>{{ w.production_no }}</b><span>{{ w.product }} × {{ w.qty }} · {{ w.reason }}</span>
            </div>
            <div v-if="!warnings.yellow.length" class="warn-none"><AppIcon name="checkCircle" :size="14" />无黄色预警</div>
          </div>
        </div>
        <div class="warn-col orange" :class="{ zero: !warnings.orange.length }">
          <div class="warn-col-head">
            <span class="warn-count orange">{{ warnings.summary.orange }}</span>
            <span class="warn-label">齐套预警</span>
          </div>
          <div class="warn-list">
            <div v-for="w in topWarn(warnings.orange)" :key="w.production_no" class="warn-item orange">
              <b>{{ w.production_no }}</b><span>{{ w.product }} × {{ w.qty }} · {{ w.reason }}</span>
            </div>
            <div v-if="!warnings.orange.length" class="warn-none"><AppIcon name="checkCircle" :size="14" />无齐套预警</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 主区：甘特 + AI 列 -->
    <div class="main-grid reveal" style="--i: 8">
      <section class="card gantt-card">
        <div class="card-head">
          <h2>设备甘特图</h2>
          <div class="legend">
            <span><i style="background: var(--bad)"></i>加急</span>
            <span><i style="background: var(--warn)"></i>常规</span>
            <span><i style="background: var(--accent)"></i>低优先</span>
            <span><i style="background: var(--info)"></i>执行中</span>
            <span><i style="background: var(--ok)"></i>已完工</span>
          </div>
        </div>
        <div class="gantt-body">
          <GanttChart :assignments="assignments" :machines="machines" :orders="orders" @report="onReport" />
        </div>
      </section>

      <aside class="ai-col">
        <div class="card ai-panel"><StrategyPanel :advice="data.advice" :llm-enabled="!!data.advice?.llm_enabled" @adopt="solve" /></div>
        <div class="card ai-panel"><RiskRadar :radar="data.radar" /></div>
        <div class="card ai-panel"><AiChat @changed="data.refresh()" /></div>
      </aside>
    </div>

    <!-- 明细 Tab -->
    <section class="card tabs-card reveal" style="--i: 9">
      <div class="tabs-bar">
        <div class="tabs" role="tablist">
          <button
            v-for="t in (['orders', 'machines', 'workers', 'versions'] as const)"
            :key="t"
            role="tab"
            :aria-selected="activeTab === t"
            :class="{ active: activeTab === t }"
            @click="activeTab = t"
          >
            <AppIcon :name="{ orders: 'package', machines: 'factory', workers: 'users', versions: 'history' }[t]" :size="15" />
            {{ { orders: '订单与交付', machines: '设备台账', workers: '技能矩阵', versions: '排产版本' }[t] }}
            <span class="tab-count">{{ tabCounts[t] }}</span>
          </button>
        </div>
        <div v-if="activeTab !== 'versions'" class="search">
          <AppIcon name="search" :size="14" class="search-ico" />
          <input
            v-model="keyword"
            class="input"
            :placeholder="{ orders: '搜索生产编号 / 产品 / 客户', machines: '搜索设备编号 / 名称 / 车间', workers: '搜索姓名 / 编号 / 车间' }[activeTab as 'orders' | 'machines' | 'workers']"
          />
          <button v-if="keyword" class="search-clear" aria-label="清空" @click="keyword = ''"><AppIcon name="close" :size="12" /></button>
        </div>
      </div>

      <div v-show="activeTab === 'orders'" class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>生产编号</th><th>产品</th><th>数量</th><th>客户</th><th>要求交期</th><th>内部承诺</th><th>计划完工</th><th>状态</th><th>交付风险</th></tr></thead>
          <tbody>
            <tr v-for="o in filteredOrders" :key="o.code">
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
            <tr v-if="!filteredOrders.length"><td colspan="9" class="empty">{{ keyword ? '没有匹配的订单' : '暂无订单' }}</td></tr>
          </tbody>
        </table>
      </div>

      <div v-show="activeTab === 'machines'" class="tbl-wrap">
        <template v-for="ws in workshops" :key="ws">
          <div v-if="filteredMachines.some((x) => x.workshop === ws)" class="ws-title">
            <AppIcon name="factory" :size="13" />{{ ws }}车间
            <span class="ws-count">{{ filteredMachines.filter((x) => x.workshop === ws).length }} 台</span>
          </div>
          <table v-if="filteredMachines.some((x) => x.workshop === ws)" class="tbl">
            <thead><tr><th>设备</th><th>名称</th><th>轴型</th><th>型号</th><th>精度</th><th>状态</th><th>利用率</th></tr></thead>
            <tbody>
              <tr v-for="m in filteredMachines.filter((x) => x.workshop === ws)" :key="m.code">
                <td class="code">{{ m.code }}</td>
                <td>{{ m.name }}</td>
                <td><Pill :tone="'info'">{{ m.axis_type }}</Pill></td>
                <td>{{ m.model }}</td>
                <td><span class="stars">{{ '★'.repeat(m.precision_grade) }}<i>{{ '★'.repeat(Math.max(5 - m.precision_grade, 0)) }}</i></span></td>
                <td><Pill :tone="m.status === 'running' ? 'ok' : m.status === 'down' ? 'bad' : 'warn'">{{ m.status }}</Pill></td>
                <td class="num">
                  <span class="util">
                    <span class="util-bar"><i :style="{ width: pct(kpis.utilization?.[m.code]) }"></i></span>
                    {{ pct(kpis.utilization?.[m.code]) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </template>
        <div v-if="!filteredMachines.length" class="empty">没有匹配的设备</div>
      </div>

      <div v-show="activeTab === 'workers'" class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>人员</th><th>车间</th><th>等级</th><th>看管比</th><th v-for="t in skillTypes" :key="t">{{ SKILL_LABEL[t] || t }}</th></tr></thead>
          <tbody>
            <tr v-for="w in filteredWorkers" :key="w.code">
              <td>{{ w.name }} <span class="wcode">({{ w.code }})</span></td>
              <td>{{ w.workshop || '—' }}</td>
              <td><span class="lv">L{{ w.level }}</span></td>
              <td class="num">{{ w.machines_per_person }} 台</td>
              <td v-for="t in skillTypes" :key="t">
                <span class="skill" :class="{ hi: (w.skills || {})[t] }">{{ (w.skills || {})[t] ? 'L' + (w.skills || {})[t] : '—' }}</span>
              </td>
            </tr>
            <tr v-if="!filteredWorkers.length"><td :colspan="4 + skillTypes.length" class="empty">没有匹配的人员</td></tr>
          </tbody>
        </table>
        <div class="diff-box"><b>技能覆盖（≥L3）</b>{{ skillTypes.map((t) => `${SKILL_LABEL[t] || t} ${skillCoverage[t]} 人`).join(' · ') }}</div>
      </div>

      <div v-show="activeTab === 'versions'" class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>版本</th><th>时间</th><th>策略</th><th>求解器</th><th>状态</th><th>按期率</th><th>拖期</th><th>耗时</th><th>说明</th><th></th></tr></thead>
          <tbody>
            <tr v-for="v in versions" :key="v.id" :class="{ current: v.id === version?.id }">
              <td class="code">#{{ v.id }}<span v-if="v.id === version?.id" class="cur-tag">当前</span></td>
              <td>{{ fmt(v.created_at) }}</td>
              <td>{{ v.strategy }}</td>
              <td>{{ v.solver }}</td>
              <td><Pill :tone="planToneOf(v.status)">{{ planStatusLabel[v.status] || v.status }}</Pill></td>
              <td class="num">{{ pct(v.metrics?.kpis?.on_time_rate) }}</td>
              <td class="num">{{ v.metrics?.kpis?.orders_late ?? '-' }}</td>
              <td class="num">{{ num(v.solve_seconds, 1) }}s</td>
              <td>{{ v.note || '-' }}</td>
              <td><button v-if="v.parent_id" class="btn ghost sm" @click="showDiff(v)"><AppIcon name="route" :size="13" />对比上一版</button></td>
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

/* ---------- 工具条 ---------- */
.toolbar { display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap; }
.version-badge {
  display: inline-flex; align-items: center; gap: 9px; font-size: 12px; color: var(--text-3);
  padding: 6px 8px 6px 13px; border: 1px solid var(--line); border-radius: 999px; background: var(--panel);
  box-shadow: var(--shadow-xs);
}
.vb-dot {
  width: 8px; height: 8px; border-radius: 50%; background: var(--ok); flex: none;
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--ok) 22%, transparent);
  animation: pulse-dot 2.4s ease-in-out infinite;
}
.vb-text { font-variant-numeric: tabular-nums; }
.toolbar-right { display: flex; gap: 10px; align-items: center; }
.select-wrap { position: relative; }
.select-ico { position: absolute; left: 11px; top: 50%; transform: translateY(-50%); color: var(--text-4); pointer-events: none; }
.strategy-select { width: 190px; padding-left: 32px; }

/* ---------- KPI ---------- */
.kpis { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; }
.kpi {
  position: relative; padding: 15px 16px 14px; border-radius: var(--radius); overflow: hidden;
  transition: transform 0.26s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.2s ease, box-shadow 0.26s ease;
}
/* 顶部彩色细线：按语义色变化 */
.kpi::before {
  content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
  background: linear-gradient(90deg, var(--accent), transparent 85%);
  opacity: 0.55; transition: opacity 0.2s ease;
}
.kpi.ok::before { background: linear-gradient(90deg, var(--ok), transparent 85%); }
.kpi.warn::before { background: linear-gradient(90deg, var(--warn), transparent 85%); }
.kpi.bad::before { background: linear-gradient(90deg, var(--bad), transparent 85%); }
.kpi:hover { transform: translateY(-3px); border-color: var(--line-strong); box-shadow: var(--shadow-lg); }
.kpi:hover::before { opacity: 1; }
.kpi > * { position: relative; z-index: 1; }
.kpi-top { display: flex; align-items: center; gap: 8px; }
.kpi-ico {
  width: 26px; height: 26px; border-radius: 8px; display: grid; place-items: center; flex: none;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), background 0.2s ease;
}
.kpi:hover .kpi-ico { transform: scale(1.1) rotate(-4deg); }
.kpi.ok .kpi-ico { color: var(--ok); background: color-mix(in srgb, var(--ok) 12%, transparent); border-color: color-mix(in srgb, var(--ok) 30%, transparent); }
.kpi.warn .kpi-ico { color: var(--warn); background: color-mix(in srgb, var(--warn) 13%, transparent); border-color: color-mix(in srgb, var(--warn) 32%, transparent); }
.kpi.bad .kpi-ico { color: var(--bad); background: color-mix(in srgb, var(--bad) 13%, transparent); border-color: color-mix(in srgb, var(--bad) 34%, transparent); }
.kpi .label { color: var(--text-3); font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.kpi-mid { display: flex; align-items: flex-end; justify-content: space-between; gap: 8px; margin: 10px 0 6px; min-height: 46px; }
.kpi .value {
  font-size: 26px; font-weight: 700; line-height: 1.15; letter-spacing: 0.2px;
  font-variant-numeric: tabular-nums; color: var(--text-bright); white-space: nowrap;
}
.kpi .value small { font-size: 12px; font-weight: 600; margin-left: 3px; color: var(--text-3); }
.kpi .value.ok { color: var(--ok); } .kpi .value.warn { color: var(--warn); } .kpi .value.bad { color: var(--bad); }
.kpi .sub { color: var(--text-4); font-size: 11px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* ---------- 三级预警 ---------- */
.warn-strip { padding: 15px 18px 16px; }
.warn-head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 12px; }
.warn-head h2 { margin: 0; font-size: 15px; font-weight: 650; color: var(--text-bright); }
.warn-sub { color: var(--text-4); font-size: 11px; }
.warn-total { margin-left: auto; display: flex; gap: 6px; }
.warn-cols { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.warn-col {
  position: relative; background: var(--deep); border: 1px solid var(--line-soft); border-radius: 12px;
  padding: 12px 14px 13px; overflow: hidden;
  transition: transform 0.24s var(--ease-out), border-color 0.2s ease, box-shadow 0.24s ease;
}
.warn-col::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; border-radius: 3px; }
.warn-col.red::before { background: var(--bad); }
.warn-col.yellow::before { background: var(--warn); }
.warn-col.orange::before { background: var(--orange); }
.warn-col:hover { transform: translateY(-2px); box-shadow: var(--shadow-sm); }
.warn-col.red:hover { border-color: color-mix(in srgb, var(--bad) 40%, transparent); }
.warn-col.yellow:hover { border-color: color-mix(in srgb, var(--warn) 40%, transparent); }
.warn-col.orange:hover { border-color: color-mix(in srgb, var(--orange) 40%, transparent); }
.warn-col.zero { opacity: 0.72; }
.warn-col-head { display: flex; align-items: baseline; gap: 9px; margin-bottom: 9px; }
.warn-count { font-size: 26px; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1.1; }
.warn-count.red { color: var(--bad); } .warn-count.yellow { color: var(--warn); } .warn-count.orange { color: var(--orange); }
.warn-label { font-size: 11px; color: var(--text-3); }
.warn-list { display: flex; flex-direction: column; gap: 5px; }
.warn-item {
  display: flex; gap: 8px; font-size: 11px; align-items: baseline; color: var(--text-3);
  padding: 4px 7px; border-radius: 7px; background: color-mix(in srgb, var(--panel) 55%, transparent);
  transition: background 0.15s ease, transform 0.18s var(--ease-out);
}
.warn-item:hover { background: var(--panel); transform: translateX(3px); }
.warn-item b { color: var(--text-bright); flex: none; font-variant-numeric: tabular-nums; }
.warn-item span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.warn-item.red b { color: var(--bad-soft); } .warn-item.yellow b { color: var(--warn-soft); } .warn-item.orange b { color: var(--orange-soft); }
.warn-none { display: flex; align-items: center; gap: 6px; color: var(--text-4); font-size: 11px; padding: 4px 2px; }

/* ---------- 主区 ---------- */
.main-grid { display: grid; grid-template-columns: minmax(0, 1fr) 360px; gap: 16px; align-items: start; }
.gantt-card { min-width: 0; }
.gantt-body { padding: 8px 8px 6px; }
.legend { display: flex; flex-wrap: wrap; gap: 12px; color: var(--text-3); font-size: 11px; }
.legend span { display: inline-flex; align-items: center; gap: 5px; }
.legend i { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }

.ai-col { display: flex; flex-direction: column; gap: 16px; }
.ai-panel { padding: 16px 18px; }

/* ---------- 明细 ---------- */
.tabs-card { overflow: hidden; }
.tabs-bar {
  display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
  padding: 10px 16px 0; border-bottom: 1px solid var(--line-soft);
}
.tabs { display: flex; gap: 2px; }
.tabs button {
  position: relative; display: inline-flex; align-items: center; gap: 7px;
  background: transparent; border: none; border-bottom: 2px solid transparent; color: var(--text-3);
  padding: 9px 13px 10px; font: inherit; font-size: 12px; cursor: pointer; white-space: nowrap;
  transition: color 0.16s ease, border-color 0.2s ease, background 0.16s ease;
}
.tabs button:hover { color: var(--text-2); background: var(--hover); border-radius: 8px 8px 0 0; }
.tabs button.active { color: var(--text-bright); border-bottom-color: var(--accent); font-weight: 600; }
.tabs button.active :deep(svg) { color: var(--accent); }
.tab-count {
  font-size: 10px; padding: 1px 6px; border-radius: 999px; color: var(--text-4);
  background: var(--deep); border: 1px solid var(--line-soft); font-variant-numeric: tabular-nums;
}
.tabs button.active .tab-count { color: var(--accent); background: var(--accent-wash); border-color: var(--accent-ring); }

.search { position: relative; width: 250px; margin-bottom: 8px; }
.search-ico { position: absolute; left: 10px; top: 50%; transform: translateY(-50%); color: var(--text-4); pointer-events: none; }
.search .input { padding: 6px 28px 6px 30px; font-size: 12px; border-radius: 999px; }
.search-clear {
  position: absolute; right: 8px; top: 50%; transform: translateY(-50%); width: 18px; height: 18px;
  border: none; border-radius: 50%; background: var(--deep); color: var(--text-3); cursor: pointer;
  display: grid; place-items: center; padding: 0; transition: background 0.15s ease, color 0.15s ease;
}
.search-clear:hover { background: var(--accent-wash); color: var(--accent); }

.tbl-wrap { padding: 12px 16px 16px; }
.ws-title {
  display: inline-flex; align-items: center; gap: 6px; font-size: 11px; color: var(--text-3); font-weight: 600;
  letter-spacing: 0.4px; margin: 12px 0 6px; padding-left: 2px;
}
.ws-count { color: var(--text-4); font-weight: 500; }
.code { color: var(--code); font-weight: 600; }
.wcode { color: var(--text-4); font-size: 11px; }
.empty { text-align: center; color: var(--text-4); padding: 22px 0 !important; }
.lv { font-size: 10.5px; padding: 1px 7px; border-radius: 6px; color: var(--text-3); background: var(--deep); border: 1px solid var(--line-soft); }
.stars { color: var(--warn); letter-spacing: 1px; }
.stars i { color: var(--line-strong); font-style: normal; opacity: 0.6; }
.util { display: inline-flex; align-items: center; gap: 8px; }
.util-bar { width: 46px; height: 5px; border-radius: 3px; background: var(--deep); overflow: hidden; display: inline-block; }
.util-bar i { display: block; height: 100%; border-radius: 3px; background: linear-gradient(90deg, var(--accent), var(--info)); }
.skill {
  display: inline-block; min-width: 30px; text-align: center; padding: 2px 7px; border-radius: 6px; font-size: 10px;
  color: var(--text-4); background: var(--deep); border: 1px solid var(--line-soft);
  transition: transform 0.18s var(--ease-spring), background 0.15s ease;
}
.skill.hi { color: var(--code); background: var(--accent-wash); border-color: var(--accent-ring); }
.skill.hi:hover { transform: scale(1.12); }
tr.current td { background: color-mix(in srgb, var(--accent) 6%, transparent); }
.cur-tag {
  margin-left: 6px; font-size: 9.5px; font-weight: 600; padding: 1px 6px; border-radius: 999px;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.diff-box {
  margin-top: 12px; padding: 11px 13px; background: var(--deep); border: 1px dashed var(--line-strong);
  border-radius: 9px; color: var(--text-3); font-size: 11px; line-height: 1.7; white-space: pre-wrap;
}
.diff-box b { color: var(--text-2); margin-right: 8px; font-weight: 600; }

@media (max-width: 1480px) {
  .kpis { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 1280px) {
  .main-grid { grid-template-columns: 1fr; }
}
@media (max-width: 760px) {
  .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .warn-cols { grid-template-columns: 1fr; }
  .strategy-select { width: 150px; }
  .search { width: 100%; }
  .warn-total { margin-left: 0; }
}
</style>
