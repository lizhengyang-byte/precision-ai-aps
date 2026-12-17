<script setup lang="ts">
import { computed, h, onMounted, ref } from 'vue'
import { NButton, NTag } from 'naive-ui'
import { useDataStore } from '@/store/modules/data'
import { useAuthStore } from '@/store/modules/auth'
import { fmt, pct, num } from '../utils'
import type { Assignment, Kpis, Progress } from '../types'
import GanttChart from '../components/GanttChart.vue'
import RiskRadar from '../components/RiskRadar.vue'
import StrategyPanel from '../components/StrategyPanel.vue'
import AiChat from '../components/AiChat.vue'
import ReportModal from '../components/ReportModal.vue'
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

/** Pill tone → NTag type */
const TONE_TYPE: Record<string, 'success' | 'warning' | 'error' | 'info' | 'default'> = {
  ok: 'success', warn: 'warning', bad: 'error', info: 'info', mute: 'default', orange: 'warning',
}
const toneType = (t: string) => TONE_TYPE[t] || 'default'
const tag = (text: string, tone: string) =>
  h(NTag, { size: 'small', bordered: false, type: toneType(tone) }, { default: () => text })

const ORDER_TABS = [
  { key: 'orders' as const, label: '订单与交付', icon: 'package' },
  { key: 'machines' as const, label: '设备台账', icon: 'factory' },
  { key: 'workers' as const, label: '技能矩阵', icon: 'users' },
  { key: 'versions' as const, label: '排产版本', icon: 'history' },
]
const SEARCH_PLACEHOLDER: Record<string, string> = {
  orders: '搜索生产编号 / 产品 / 客户',
  machines: '搜索设备编号 / 名称 / 车间',
  workers: '搜索姓名 / 编号 / 车间',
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

function topWarn(list: any[]) {
  return (list || []).slice(0, 4)
}

// ---- NDataTable 列定义（仅渲染层，不改业务逻辑） ----

const orderColumns = [
  { title: '生产编号', key: 'code', render: (o: any) => h('span', { class: 'code' }, o.code) },
  { title: '产品', render: (o: any) => `${o.product_code} ${o.product_name}` },
  { title: '数量', key: 'qty', align: 'right' as const },
  { title: '客户', key: 'customer' },
  { title: '要求交期', render: (o: any) => fmt(o.due_date) },
  { title: '内部承诺', render: (o: any) => (o.planned_due_date ? fmt(o.planned_due_date) : '—') },
  { title: '计划完工', render: (o: any) => plannedEnd(o.code) },
  { title: '状态', render: (o: any) => tag(orderLabel(o.code), orderTone(o.code)) },
  {
    title: '交付风险',
    render: (o: any) => {
      const r = riskByCode.value[o.code]
      return r ? tag(`${r.level} · ${r.reason}`, riskTone(r.level)) : tag('未排产', 'mute')
    },
  },
]

const machineColumns = [
  { title: '设备', key: 'code', render: (m: any) => h('span', { class: 'code' }, m.code) },
  { title: '名称', key: 'name' },
  { title: '轴型', render: (m: any) => tag(m.axis_type, 'info') },
  { title: '型号', key: 'model' },
  {
    title: '精度',
    render: (m: any) => h('span', { class: 'stars' }, [
      '★'.repeat(m.precision_grade || 0),
      h('i', null, '★'.repeat(Math.max(5 - (m.precision_grade || 0), 0))),
    ]),
  },
  {
    title: '状态',
    render: (m: any) => tag(m.status, m.status === 'running' ? 'ok' : m.status === 'down' ? 'bad' : 'warn'),
  },
  {
    title: '利用率',
    align: 'right' as const,
    render: (m: any) => {
      const u = kpis.value.utilization?.[m.code]
      return h('span', { class: 'util' }, [
        h('span', { class: 'util-bar' }, [h('i', { style: { width: pct(u) } })]),
        pct(u),
      ])
    },
  },
]

const workerColumns = [
  { title: '人员', render: (w: any) => h('span', null, [w.name, h('span', { class: 'wcode' }, ` (${w.code})`)]) },
  { title: '车间', render: (w: any) => w.workshop || '—' },
  { title: '等级', render: (w: any) => h('span', { class: 'lv' }, `L${w.level}`) },
  { title: '看管比', align: 'right' as const, render: (w: any) => `${w.machines_per_person} 台` },
  ...skillTypes.map((t) => ({
    title: SKILL_LABEL[t] || t,
    render: (w: any) => {
      const s = (w.skills || {})[t]
      return h('span', { class: ['skill', { hi: s }] }, s ? `L${s}` : '—')
    },
  })),
]

const versionColumns = [
  {
    title: '版本',
    render: (v: any) => h('span', null, [
      h('span', { class: 'code' }, `#${v.id}`),
      v.id === version.value?.id ? h('span', { class: 'cur-tag' }, '当前') : null,
    ]),
  },
  { title: '时间', render: (v: any) => fmt(v.created_at) },
  { title: '策略', key: 'strategy' },
  { title: '求解器', key: 'solver' },
  { title: '状态', render: (v: any) => tag(planStatusLabel[v.status] || v.status, planToneOf(v.status)) },
  { title: '按期率', align: 'right' as const, render: (v: any) => pct(v.metrics?.kpis?.on_time_rate) },
  { title: '拖期', align: 'right' as const, render: (v: any) => v.metrics?.kpis?.orders_late ?? '-' },
  { title: '耗时', align: 'right' as const, render: (v: any) => `${num(v.solve_seconds, 1)}s` },
  { title: '说明', render: (v: any) => v.note || '-' },
  {
    title: '',
    render: (v: any) =>
      v.parent_id
        ? h(NButton, { size: 'tiny', quaternary: true, type: 'primary', onClick: () => showDiff(v) }, { default: () => '对比上一版' })
        : null,
  },
]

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
    <NCard :bordered="false" class="card-wrapper toolbar">
      <div class="toolbar-inner">
        <span class="version-badge">
          <span class="vb-dot"></span>
          <span class="vb-text">{{ versionBadge }}</span>
          <NTag size="small" :bordered="false" :type="toneType(planToneOf(data.planStatus))">
            {{ planStatusLabel[data.planStatus] || '未排产' }}
          </NTag>
        </span>
        <div class="toolbar-right">
          <NSelect v-model:value="strategy" :options="STRATEGIES" class="strategy-select" size="small" />
          <NButton type="primary" :loading="data.solving" :disabled="data.solving" @click="solve">
            <template #icon><SvgIcon v-if="!data.solving" icon="play" class="text-14px" /></template>
            {{ data.solving ? '求解中…' : '开始排产' }}
          </NButton>
        </div>
      </div>
    </NCard>

    <!-- KPI -->
    <div class="kpis">
      <NCard v-for="c in kpiCards" :key="c.label" :bordered="false" class="card-wrapper kpi" :class="c.tone">
        <div class="kpi-top">
          <span class="kpi-ico"><SvgIcon :icon="c.icon" class="text-17px" /></span>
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
      </NCard>
    </div>

    <!-- 三级交期预警（红/黄/橙） -->
    <NCard v-if="warnings" :bordered="false" class="card-wrapper warn-strip">
      <div class="warn-head">
        <h2>三级交期预警</h2>
        <span class="warn-sub">红：交期前 3 天 / 已逾期 · 黄：交期前 7 天 · 橙：齐套前 3 天未备</span>
        <div class="warn-total">
          <NTag size="small" :bordered="false" :type="warnings.summary.red ? 'error' : 'success'">红 {{ warnings.summary.red }}</NTag>
          <NTag size="small" :bordered="false" :type="warnings.summary.yellow ? 'warning' : 'default'">黄 {{ warnings.summary.yellow }}</NTag>
          <NTag size="small" :bordered="false" :type="warnings.summary.orange ? 'warning' : 'default'">橙 {{ warnings.summary.orange }}</NTag>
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
            <div v-if="!warnings.red.length" class="warn-none"><SvgIcon icon="checkCircle" class="text-14px" />无红色预警</div>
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
            <div v-if="!warnings.yellow.length" class="warn-none"><SvgIcon icon="checkCircle" class="text-14px" />无黄色预警</div>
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
            <div v-if="!warnings.orange.length" class="warn-none"><SvgIcon icon="checkCircle" class="text-14px" />无齐套预警</div>
          </div>
        </div>
      </div>
    </NCard>

    <!-- 主区：甘特 + AI 列 -->
    <div class="main-grid">
      <NCard :bordered="false" class="card-wrapper gantt-card">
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
      </NCard>

      <aside class="ai-col">
        <NCard :bordered="false" class="card-wrapper ai-panel"><StrategyPanel :advice="data.advice" :llm-enabled="!!data.advice?.llm_enabled" @adopt="solve" /></NCard>
        <NCard :bordered="false" class="card-wrapper ai-panel"><RiskRadar :radar="data.radar" /></NCard>
        <NCard :bordered="false" class="card-wrapper ai-panel"><AiChat @changed="data.refresh()" /></NCard>
      </aside>
    </div>

    <!-- 明细 Tab -->
    <NCard :bordered="false" class="card-wrapper tabs-card">
      <div class="tabs-head">
        <NTabs v-model:value="activeTab" type="line" class="tabs">
          <NTab v-for="t in ORDER_TABS" :key="t.key" :name="t.key">
            <SvgIcon :icon="t.icon" class="text-15px" />{{ t.label }}
            <span class="tab-count">{{ tabCounts[t.key] }}</span>
          </NTab>
        </NTabs>
        <NInput
          v-if="activeTab !== 'versions'"
          v-model:value="keyword"
          clearable
          class="search"
          :placeholder="SEARCH_PLACEHOLDER[activeTab]"
        >
          <template #prefix><SvgIcon icon="search" class="text-14px" /></template>
        </NInput>
      </div>

      <div class="tab-body">
        <template v-if="activeTab === 'orders'">
          <NDataTable :columns="orderColumns" :data="filteredOrders" :row-key="(o: any) => o.code" size="small" :bordered="false" />
          <NEmpty v-if="!filteredOrders.length" description="暂无订单" class="tab-empty" />
        </template>

        <template v-else-if="activeTab === 'machines'">
          <template v-for="ws in workshops" :key="ws">
            <template v-if="filteredMachines.some((x) => x.workshop === ws)">
              <div class="ws-title">
                <SvgIcon icon="factory" class="text-13px" />{{ ws }}车间
                <span class="ws-count">{{ filteredMachines.filter((x) => x.workshop === ws).length }} 台</span>
              </div>
              <NDataTable
                :columns="machineColumns"
                :data="filteredMachines.filter((x) => x.workshop === ws)"
                :row-key="(m: any) => m.code"
                size="small"
                :bordered="false"
              />
            </template>
          </template>
          <NEmpty v-if="!filteredMachines.length" description="没有匹配的设备" class="tab-empty" />
        </template>

        <template v-else-if="activeTab === 'workers'">
          <NDataTable :columns="workerColumns" :data="filteredWorkers" :row-key="(w: any) => w.code" size="small" :bordered="false" :scroll-x="1100" />
          <NEmpty v-if="!filteredWorkers.length" description="没有匹配的人员" class="tab-empty" />
          <div class="diff-box"><b>技能覆盖（≥L3）</b>{{ skillTypes.map((t) => `${SKILL_LABEL[t] || t} ${skillCoverage[t]} 人`).join(' · ') }}</div>
        </template>

        <template v-else>
          <NDataTable
            :columns="versionColumns"
            :data="versions"
            :row-key="(v: any) => v.id"
            size="small"
            :bordered="false"
            :row-props="(v: any) => ({ class: v.id === version?.id ? 'current-row' : '' })"
          />
          <NEmpty v-if="!versions.length" description="暂无版本" class="tab-empty" />
          <div v-if="diffText" class="diff-box">{{ diffText }}</div>
        </template>
      </div>
    </NCard>

    <ReportModal :assignment="reporting" @close="reporting = null" @saved="data.refresh()" />
  </div>
</template>

<style scoped>
.dash { display: flex; flex-direction: column; gap: 16px; }

/* ---------- 工具条 ---------- */
.toolbar :deep(.n-card__content) { padding: 10px 16px; }
.toolbar-inner { display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap; }
.version-badge {
  display: inline-flex; align-items: center; gap: 9px; font-size: 12px; color: var(--text-3);
  padding: 6px 8px 6px 13px; border: 1px solid var(--line); border-radius: 999px; background: var(--bg-soft);
}
.vb-dot {
  width: 8px; height: 8px; border-radius: 50%; background: var(--ok); flex: none;
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--ok) 22%, transparent);
  animation: pulse-dot 2.4s ease-in-out infinite;
}
.vb-text { font-variant-numeric: tabular-nums; }
.toolbar-right { display: flex; gap: 10px; align-items: center; }
.strategy-select { width: 190px; }

/* ---------- KPI ---------- */
.kpis { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; }
.kpi { position: relative; overflow: hidden; transition: transform 0.26s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.26s ease; }
.kpi::before {
  content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px; z-index: 1;
  background: linear-gradient(90deg, var(--accent), transparent 85%); opacity: 0.55; transition: opacity 0.2s ease;
}
.kpi.ok::before { background: linear-gradient(90deg, var(--ok), transparent 85%); }
.kpi.warn::before { background: linear-gradient(90deg, var(--warn), transparent 85%); }
.kpi.bad::before { background: linear-gradient(90deg, var(--bad), transparent 85%); }
.kpi:hover { transform: translateY(-3px); box-shadow: var(--shadow-lg); }
.kpi:hover::before { opacity: 1; }
.kpi :deep(.n-card__content) { padding: 15px 16px 14px; }
.kpi-top { display: flex; align-items: center; gap: 8px; }
.kpi-ico {
  width: 26px; height: 26px; border-radius: 8px; display: grid; place-items: center; flex: none;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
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
.warn-strip :deep(.n-card__content) { padding: 15px 18px 16px; }
.warn-head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 12px; }
.warn-head h2 { margin: 0; font-size: 15px; font-weight: 650; color: var(--text-bright); }
.warn-sub { color: var(--text-4); font-size: 11px; }
.warn-total { margin-left: auto; display: flex; gap: 6px; }
.warn-cols { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.warn-col {
  position: relative; background: var(--deep); border: 1px solid var(--line-soft); border-radius: 12px;
  padding: 12px 14px 13px; overflow: hidden;
  transition: transform 0.24s ease, border-color 0.2s ease, box-shadow 0.24s ease;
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
  transition: background 0.15s ease, transform 0.18s ease;
}
.warn-item:hover { background: var(--panel); transform: translateX(3px); }
.warn-item b { color: var(--text-bright); flex: none; font-variant-numeric: tabular-nums; }
.warn-item span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.warn-item.red b { color: var(--bad-soft); } .warn-item.yellow b { color: var(--warn-soft); } .warn-item.orange b { color: var(--orange-soft); }
.warn-none { display: flex; align-items: center; gap: 6px; color: var(--text-4); font-size: 11px; padding: 4px 2px; }

/* ---------- 主区 ---------- */
.main-grid { display: grid; grid-template-columns: minmax(0, 1fr) 360px; gap: 16px; align-items: start; }
.gantt-card { min-width: 0; }
.gantt-card :deep(.n-card__content) { padding: 8px 8px 6px; }
.gantt-body { padding: 8px 8px 6px; }
.legend { display: flex; flex-wrap: wrap; gap: 12px; color: var(--text-3); font-size: 11px; }
.legend span { display: inline-flex; align-items: center; gap: 5px; }
.legend i { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }

.ai-col { display: flex; flex-direction: column; gap: 16px; }
.ai-panel :deep(.n-card__content) { padding: 16px 18px; }

/* ---------- 明细 ---------- */
.tabs-card :deep(.n-card__content) { padding: 0; }
.tabs-head {
  display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
  padding: 6px 16px 0; border-bottom: 1px solid var(--line-soft);
}
.tabs { flex: 1; min-width: 0; }
.tabs :deep(.n-tab) { padding: 9px 13px 10px; }
.tab-count {
  margin-left: 6px; font-size: 10px; padding: 1px 6px; border-radius: 999px; color: var(--text-4);
  background: var(--deep); border: 1px solid var(--line-soft); font-variant-numeric: tabular-nums;
}
.tabs :deep(.n-tab--active) .tab-count { color: var(--accent); background: var(--accent-wash); border-color: var(--accent-ring); }
.search { width: 250px; margin-bottom: 8px; }
.tab-body { padding: 12px 16px 16px; }
.tab-empty { padding: 18px 0; }

.ws-title {
  display: inline-flex; align-items: center; gap: 6px; font-size: 11px; color: var(--text-3); font-weight: 600;
  letter-spacing: 0.4px; margin: 12px 0 6px; padding-left: 2px;
}
.ws-count { color: var(--text-4); font-weight: 500; }
.code { color: var(--code); font-weight: 600; }
.wcode { color: var(--text-4); font-size: 11px; }
.lv { font-size: 10.5px; padding: 1px 7px; border-radius: 6px; color: var(--text-3); background: var(--deep); border: 1px solid var(--line-soft); }
.stars { color: var(--warn); letter-spacing: 1px; }
.stars i { color: var(--line-strong); font-style: normal; opacity: 0.6; }
.util { display: inline-flex; align-items: center; gap: 8px; font-variant-numeric: tabular-nums; }
.util-bar { width: 46px; height: 5px; border-radius: 3px; background: var(--deep); overflow: hidden; display: inline-block; }
.util-bar i { display: block; height: 100%; border-radius: 3px; background: linear-gradient(90deg, var(--accent), var(--info)); }
.skill {
  display: inline-block; min-width: 30px; text-align: center; padding: 2px 7px; border-radius: 6px; font-size: 10px;
  color: var(--text-4); background: var(--deep); border: 1px solid var(--line-soft);
}
.skill.hi { color: var(--code); background: var(--accent-wash); border-color: var(--accent-ring); }
.current-row td { background: color-mix(in srgb, var(--accent) 6%, transparent) !important; }
.cur-tag {
  margin-left: 6px; font-size: 9.5px; font-weight: 600; padding: 1px 6px; border-radius: 999px;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.diff-box {
  margin-top: 12px; padding: 11px 13px; background: var(--deep); border: 1px dashed var(--line-strong);
  border-radius: 9px; color: var(--text-3); font-size: 11px; line-height: 1.7; white-space: pre-wrap;
}
.diff-box b { color: var(--text-2); margin-right: 8px; font-weight: 600; }

@keyframes pulse-dot { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }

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
