<script setup lang="ts">
import { computed, h, onMounted, ref } from 'vue'
import type { DataTableColumns } from 'naive-ui'
import { NTag } from 'naive-ui'
import { api, apiError } from '../api'
import { toast } from '../toast'
import { fmtDate, num, pct, shortTime } from '../utils'
import SvgIcon from '@/components/custom/svg-icon.vue'
import AnimatedNumber from '../components/common/AnimatedNumber.vue'
import RingProgress from '../components/common/RingProgress.vue'

const dispatch = ref<any>(null)
const oee = ref<any>(null)
const capacity = ref<any>(null)
const planState = ref<any>(null)
const loading = ref(true)
const keyword = ref('')

const cards = computed(() => dispatch.value?.cards || [])
const oeeMachines = computed(() => oee.value?.machines || [])
const oeeOverall = computed(() => oee.value?.overall || {})
const capDays = computed(() => capacity.value?.days || [])
const capMachines = computed(() => capacity.value?.summary?.machines || [])

const filteredCards = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  if (!kw) return cards.value
  return cards.value.filter((c: any) =>
    [c.machine, c.order_code, c.op_name, c.operator].some((f) => String(f ?? '').toLowerCase().includes(kw)),
  )
})
const filteredOee = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  if (!kw) return oeeMachines.value
  return oeeMachines.value.filter((m: any) => String(m.machine ?? '').toLowerCase().includes(kw))
})

const PLAN_LABEL: Record<string, string> = {
  ok: '草稿', submitted: '待审批', approved: '已审批', rejected: '已驳回', published: '已发布', archived: '已归档',
}
const statusLabel = computed(() => PLAN_LABEL[planState.value?.version?.status] || '-')
const planTone = computed(() => {
  const s = planState.value?.version?.status
  return s === 'published' ? 'ok' : s === 'submitted' ? 'warn' : s === 'approved' ? 'info' : 'mute'
})

const summary = computed(() => {
  const o = oeeOverall.value
  return [
    { label: '计划状态', value: statusLabel.value, tone: planTone.value, icon: 'shield', sub: `版本 #${planState.value?.version?.id ?? '-'}` },
    { label: '当班工序', value: dispatch.value?.summary?.tasks ?? 0, unit: '道', tone: '', icon: 'clipboard', sub: `超时 ${dispatch.value?.summary?.overdue ?? 0} 道` },
    { label: '换型次数', value: dispatch.value?.summary?.changeovers ?? 0, unit: '次', tone: '', icon: 'wrench', sub: `派工日期 ${fmtDate(dispatch.value?.date)}` },
    { label: '整体 OEE', value: (o.oee || 0) * 100, unit: '%', tone: (o.oee || 0) >= 0.7 ? 'ok' : (o.oee || 0) >= 0.5 ? 'warn' : 'bad', icon: 'gauge', sub: `可用 ${pct(o.availability)} · 性能 ${pct(o.performance)} · 良品 ${pct(o.quality)}`, ring: o.oee || 0 },
  ]
})

function taskTone(s: string) {
  return s === 'done' ? 'ok' : s === 'doing' ? 'info' : 'mute'
}

function heatClass(u: number) {
  if (u >= 0.9) return 'h4'
  if (u >= 0.75) return 'h3'
  if (u >= 0.5) return 'h2'
  if (u >= 0.25) return 'h1'
  return 'h0'
}

const HEAT_LEGEND = [
  { cls: 'h0', label: '<25%' },
  { cls: 'h1', label: '25–50%' },
  { cls: 'h2', label: '50–75%' },
  { cls: 'h3', label: '75–90%' },
  { cls: 'h4', label: '≥90%' },
]

/* ---- Naive UI 表格列定义（仅渲染层，不改动任何业务逻辑） ---- */
const TONE_TYPE: Record<string, 'success' | 'warning' | 'error' | 'info' | 'default'> = {
  ok: 'success', warn: 'warning', bad: 'error', info: 'info', orange: 'warning', mute: 'default',
}
function toneType(tone: string) {
  return TONE_TYPE[tone] || 'default'
}
function tagCell(type: string, text: string) {
  return h(NTag, { size: 'small', bordered: false, type }, { default: () => text })
}

const dispatchColumns: DataTableColumns<any> = [
  { title: '设备', key: 'machine', width: 96, render: (c: any) => h('span', { class: 'code' }, c.machine) },
  { title: '订单', key: 'order_code', ellipsis: { tooltip: true }, render: (c: any) => c.order_code },
  { title: '工序', key: 'op_name', ellipsis: { tooltip: true }, render: (c: any) => c.op_name },
  { title: '人员', key: 'operator', width: 84, render: (c: any) => c.operator },
  {
    title: '时间', key: 'time', width: 172,
    render: (c: any) =>
      h('span', { class: 'time-cell' }, [shortTime(c.start), h(SvgIcon, { icon: 'arrowRight', class: 'text-12px' }), shortTime(c.end)]),
  },
  { title: '数量', key: 'quantity', width: 72, align: 'right', render: (c: any) => h('span', { class: 'num' }, c.quantity) },
  { title: '换型', key: 'changeover', width: 92, align: 'center', render: (c: any) => tagCell(c.changeover ? 'warning' : 'default', c.changeover ? '需换型' : '连续') },
  { title: '冻结', key: 'frozen', width: 92, align: 'center', render: (c: any) => tagCell(c.frozen ? 'success' : 'default', c.frozen ? '已冻结' : '可重排') },
  { title: '状态', key: 'status', width: 92, align: 'center', render: (c: any) => tagCell(toneType(taskTone(c.status)), c.status) },
]

const oeeColumns: DataTableColumns<any> = [
  { title: '设备', key: 'machine', width: 96, render: (m: any) => h('span', { class: 'code' }, m.machine) },
  { title: '可用率', key: 'availability', align: 'right', render: (m: any) => h('span', { class: 'num' }, pct(m.availability)) },
  { title: '性能率', key: 'performance', align: 'right', render: (m: any) => h('span', { class: 'num' }, pct(m.performance)) },
  { title: '良品率', key: 'quality', align: 'right', render: (m: any) => h('span', { class: 'num' }, pct(m.quality)) },
  {
    title: 'OEE', key: 'oee', width: 150,
    render: (m: any) => {
      const t = m.oee >= 0.7 ? 'ok' : m.oee >= 0.5 ? 'warn' : 'bad'
      return h('span', { class: 'oee' }, [
        h('span', { class: 'oee-bar' }, [h('i', { style: { width: pct(m.oee) }, class: t })]),
        h('b', { class: t }, pct(m.oee)),
      ])
    },
  },
  { title: '计划工时', key: 'scheduled_hours', align: 'right', render: (m: any) => h('span', { class: 'num' }, `${num(m.scheduled_hours, 1)}h`) },
  { title: '停机', key: 'downtime_hours', align: 'right', render: (m: any) => h('span', { class: 'num' }, `${num(m.downtime_hours, 1)}h`) },
]

const capacityColumns = computed<DataTableColumns<any>>(() => [
  { title: '设备', key: 'machine', width: 96, render: (r: any) => h('span', { class: 'code' }, r.machine) },
  ...capDays.value.map((d: any) => ({
    title: d.date.slice(5),
    key: d.date,
    width: 76,
    align: 'center' as const,
    render: (r: any) => h('span', { class: ['cell', heatClass(d.utilization[r.machine] || 0)] }, pct(d.utilization[r.machine])),
  })),
])

const capRows = computed(() => capMachines.value.map((m: string) => ({ machine: m })))

onMounted(async () => {
  try {
    const [d, o, c, p] = await Promise.all([api.dispatch(), api.oee(), api.capacity(7), api.planState()])
    dispatch.value = d.data
    oee.value = o.data
    capacity.value = c.data
    planState.value = p.data
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="dispatch">
    <NSpace vertical :size="16">
      <template v-if="loading">
        <div class="kpis">
          <NCard v-for="i in 4" :key="i" :bordered="false">
            <NSkeleton text :repeat="3" />
          </NCard>
        </div>
        <NCard :bordered="false"><NSkeleton text :repeat="8" /></NCard>
      </template>

      <template v-else>
        <div class="kpis">
          <NCard
            v-for="(c, i) in summary"
            :key="c.label"
            :bordered="false"
            class="kpi reveal"
            :class="c.tone"
            :style="{ '--i': i }"
          >
            <div class="kpi-top">
              <span class="kpi-ico"><SvgIcon :icon="c.icon" class="text-17px" /></span>
              <span class="label">{{ c.label }}</span>
            </div>
            <div class="kpi-mid">
              <div class="value" :class="c.tone">
                <template v-if="c.unit"><AnimatedNumber :value="c.value" :decimals="0" /><small>{{ c.unit }}</small></template>
                <template v-else>{{ c.value }}</template>
              </div>
              <RingProgress v-if="c.ring !== undefined" :value="c.ring" :size="46" :stroke="5" :tone="(c.tone as any) || 'accent'" />
            </div>
            <div class="sub">{{ c.sub }}</div>
          </NCard>
        </div>

        <NCard :bordered="false" class="reveal" style="--i: 4">
          <template #header>
            <div class="p-head">
              <div class="p-title">
                <h2>当日派工单</h2>
                <span class="p-sub">按设备排序 · 标注换型与冻结</span>
              </div>
              <NInput v-model:value="keyword" clearable placeholder="搜索设备 / 订单 / 工序 / 人员" class="search">
                <template #prefix><SvgIcon icon="search" class="text-14px" /></template>
              </NInput>
            </div>
          </template>
          <NDataTable
            :columns="dispatchColumns"
            :data="filteredCards"
            :row-key="(r: any) => r.id"
            size="small"
            :bordered="false"
          >
            <template #empty><NEmpty :description="keyword ? '没有匹配的派工' : '当班无派工'" /></template>
          </NDataTable>
        </NCard>

        <NCard :bordered="false" class="reveal" style="--i: 5">
          <template #header>
            <div class="p-head">
              <div class="p-title">
                <h2>设备 OEE</h2>
                <span class="p-sub">可用率 × 性能率 × 良品率</span>
              </div>
            </div>
          </template>
          <NDataTable
            :columns="oeeColumns"
            :data="filteredOee"
            :row-key="(r: any) => r.machine"
            size="small"
            :bordered="false"
          >
            <template #empty><NEmpty description="暂无 OEE 数据" /></template>
          </NDataTable>
          <div class="note">{{ oee.basis || '' }}</div>
        </NCard>

        <NCard :bordered="false" class="reveal" style="--i: 6">
          <template #header>
            <div class="p-head">
              <div class="p-title">
                <h2>未来 7 天产能负荷</h2>
                <span class="p-sub">颜色越深负荷越高</span>
              </div>
              <div class="heat-legend">
                <span v-for="h in HEAT_LEGEND" :key="h.cls"><i :class="h.cls"></i>{{ h.label }}</span>
              </div>
            </div>
          </template>
          <NDataTable
            :columns="capacityColumns"
            :data="capRows"
            :row-key="(r: any) => r.machine"
            size="small"
            :bordered="false"
            :scroll-x="capDays.length * 76 + 96"
          >
            <template #empty><NEmpty description="暂无产能数据" /></template>
          </NDataTable>
          <div class="note">{{ capacity.summary?.basis || '' }}</div>
        </NCard>
      </template>
    </NSpace>
  </div>
</template>

<style scoped>
.dispatch { min-width: 0; }

.kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }

.kpi { position: relative; overflow: hidden; transition: transform 0.26s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.26s ease; }
.kpi :deep(.n-card__content) { padding: 15px 16px 14px; }
.kpi::before {
  content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px; z-index: 1;
  background: linear-gradient(90deg, var(--accent), transparent 85%); opacity: 0.55; transition: opacity 0.2s ease;
}
.kpi.ok::before { background: linear-gradient(90deg, var(--ok), transparent 85%); }
.kpi.warn::before { background: linear-gradient(90deg, var(--warn), transparent 85%); }
.kpi.bad::before { background: linear-gradient(90deg, var(--bad), transparent 85%); }
.kpi:hover { transform: translateY(-3px); box-shadow: var(--shadow-lg); }
.kpi:hover::before { opacity: 1; }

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
.kpi .label { color: var(--text-3); font-size: 12px; }
.kpi-mid { display: flex; align-items: flex-end; justify-content: space-between; gap: 8px; margin: 10px 0 6px; min-height: 46px; }
.kpi .value { font-size: 26px; font-weight: 700; line-height: 1.15; font-variant-numeric: tabular-nums; color: var(--text-bright); white-space: nowrap; }
.kpi .value small { font-size: 12px; font-weight: 600; margin-left: 3px; color: var(--text-3); }
.kpi .value.ok { color: var(--ok); } .kpi .value.warn { color: var(--warn); } .kpi .value.bad { color: var(--bad); }
.kpi .sub { color: var(--text-4); font-size: 11px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.p-head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.p-title { display: flex; align-items: center; gap: 10px; min-width: 0; flex-wrap: wrap; }
.p-title h2 { display: inline-flex; align-items: center; gap: 9px; margin: 0; font-size: 15px; font-weight: 650; letter-spacing: 0.2px; color: var(--text-bright); }
.p-title h2::before {
  content: ""; width: 3px; height: 14px; border-radius: 2px; flex: none;
  background: linear-gradient(180deg, var(--accent), var(--accent-soft)); box-shadow: 0 0 10px var(--accent-ring);
}
.p-sub { color: var(--text-4); font-size: 11px; }
.search { width: 240px; margin-left: auto; }

.code { color: var(--code); font-weight: 600; }
.num { font-variant-numeric: tabular-nums; }
.time-cell { color: var(--text-2); font-variant-numeric: tabular-nums; display: inline-flex; align-items: center; gap: 3px; }
.time-cell :deep(svg) { color: var(--text-4); }
b.ok { color: var(--ok); } b.warn { color: var(--warn); } b.bad { color: var(--bad); }

.oee { display: inline-flex; align-items: center; gap: 8px; }
.oee-bar { width: 50px; height: 5px; border-radius: 3px; background: var(--deep); overflow: hidden; display: inline-block; }
.oee-bar i { display: block; height: 100%; border-radius: 3px; animation: grow-x 0.8s cubic-bezier(0.16, 1, 0.3, 1) both; transform-origin: left; }
.oee-bar i.ok { background: var(--ok); } .oee-bar i.warn { background: var(--warn); } .oee-bar i.bad { background: var(--bad); }
@keyframes grow-x { from { transform: scaleX(0); } to { transform: scaleX(1); } }

.heat-legend { margin-left: auto; display: flex; align-items: center; gap: 10px; font-size: 10.5px; color: var(--text-4); }
.heat-legend span { display: inline-flex; align-items: center; gap: 4px; }
.heat-legend i { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
.cell {
  display: inline-block; min-width: 54px; padding: 5px 8px; border-radius: 7px; text-align: center;
  font-variant-numeric: tabular-nums; font-weight: 500;
  transition: transform 0.18s var(--ease-spring), box-shadow 0.18s ease;
}
.cell:hover { transform: scale(1.1); box-shadow: var(--shadow-sm); }
.cell.h0, .heat-legend i.h0 { background: color-mix(in srgb, var(--ok) 16%, transparent); color: var(--text-2); }
.cell.h1, .heat-legend i.h1 { background: color-mix(in srgb, var(--info) 28%, transparent); color: var(--text-bright); }
.cell.h2, .heat-legend i.h2 { background: color-mix(in srgb, var(--accent) 48%, transparent); color: #fff; }
.cell.h3, .heat-legend i.h3 { background: color-mix(in srgb, var(--warn) 62%, transparent); color: #1f1300; }
.cell.h4, .heat-legend i.h4 { background: color-mix(in srgb, var(--bad) 72%, transparent); color: #fff; }

.note { margin-top: 4px; color: var(--text-4); font-size: 11px; line-height: 1.6; }

@media (max-width: 900px) {
  .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .search { width: 100%; margin-left: 0; }
}
</style>
