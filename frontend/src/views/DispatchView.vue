<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api, apiError } from '../api'
import { toast } from '../toast'
import { fmtDate, num, pct, shortTime } from '../utils'
import Pill from '../components/Pill.vue'
import AppIcon from '../components/common/AppIcon.vue'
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
    <div v-if="loading" class="loading-wrap">
      <div class="kpis">
        <div v-for="i in 4" :key="i" class="card kpi-skeleton"><div class="skeleton" style="height: 14px; width: 50%"></div><div class="skeleton" style="height: 30px; width: 70%"></div><div class="skeleton" style="height: 11px; width: 90%"></div></div>
      </div>
      <div class="card" style="padding: 18px"><div class="skeleton" style="height: 200px"></div></div>
    </div>

    <template v-else>
      <div class="kpis">
        <div v-for="(c, i) in summary" :key="c.label" class="kpi card reveal" :class="c.tone" :style="{ '--i': i }">
          <div class="kpi-top">
            <span class="kpi-ico"><AppIcon :name="c.icon" :size="17" /></span>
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
        </div>
      </div>

      <section class="card reveal" style="--i: 4">
        <div class="card-head">
          <h2>当日派工单</h2>
          <span class="card-title-sub">按设备排序 · 标注换型与冻结</span>
          <div class="search">
            <AppIcon name="search" :size="14" class="search-ico" />
            <input v-model="keyword" class="input" placeholder="搜索设备 / 订单 / 工序 / 人员" />
            <button v-if="keyword" class="search-clear" aria-label="清空" @click="keyword = ''"><AppIcon name="close" :size="12" /></button>
          </div>
        </div>
        <div class="tbl-wrap">
          <table class="tbl">
            <thead><tr><th>设备</th><th>订单</th><th>工序</th><th>人员</th><th>时间</th><th>数量</th><th>换型</th><th>冻结</th><th>状态</th></tr></thead>
            <tbody>
              <tr v-for="c in filteredCards" :key="c.id">
                <td class="code">{{ c.machine }}</td>
                <td>{{ c.order_code }}</td>
                <td>{{ c.op_name }}</td>
                <td>{{ c.operator }}</td>
                <td class="time-cell">{{ shortTime(c.start) }} <AppIcon name="arrowRight" :size="12" /> {{ shortTime(c.end) }}</td>
                <td class="num">{{ c.quantity }}</td>
                <td><Pill :tone="c.changeover ? 'warn' : 'mute'">{{ c.changeover ? '需换型' : '连续' }}</Pill></td>
                <td><Pill :tone="c.frozen ? 'ok' : 'mute'">{{ c.frozen ? '已冻结' : '可重排' }}</Pill></td>
                <td><Pill :tone="taskTone(c.status)">{{ c.status }}</Pill></td>
              </tr>
              <tr v-if="!filteredCards.length"><td colspan="9" class="empty">{{ keyword ? '没有匹配的派工' : '当班无派工' }}</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="card reveal" style="--i: 5">
        <div class="card-head">
          <h2>设备 OEE</h2>
          <span class="card-title-sub">可用率 × 性能率 × 良品率</span>
        </div>
        <div class="tbl-wrap">
          <table class="tbl">
            <thead><tr><th>设备</th><th>可用率</th><th>性能率</th><th>良品率</th><th>OEE</th><th>计划工时</th><th>停机</th></tr></thead>
            <tbody>
              <tr v-for="m in filteredOee" :key="m.machine">
                <td class="code">{{ m.machine }}</td>
                <td class="num">{{ pct(m.availability) }}</td>
                <td class="num">{{ pct(m.performance) }}</td>
                <td class="num">{{ pct(m.quality) }}</td>
                <td class="num">
                  <span class="oee">
                    <span class="oee-bar"><i :style="{ width: pct(m.oee) }" :class="m.oee >= 0.7 ? 'ok' : m.oee >= 0.5 ? 'warn' : 'bad'"></i></span>
                    <b :class="m.oee >= 0.7 ? 'ok' : m.oee >= 0.5 ? 'warn' : 'bad'">{{ pct(m.oee) }}</b>
                  </span>
                </td>
                <td class="num">{{ num(m.scheduled_hours, 1) }}h</td>
                <td class="num">{{ num(m.downtime_hours, 1) }}h</td>
              </tr>
              <tr v-if="!filteredOee.length"><td colspan="7" class="empty">暂无 OEE 数据</td></tr>
            </tbody>
          </table>
        </div>
        <div class="note">{{ oee.basis || '' }}</div>
      </section>

      <section class="card reveal" style="--i: 6">
        <div class="card-head">
          <h2>未来 7 天产能负荷</h2>
          <span class="card-title-sub">颜色越深负荷越高</span>
          <div class="heat-legend">
            <span v-for="h in HEAT_LEGEND" :key="h.cls"><i :class="h.cls"></i>{{ h.label }}</span>
          </div>
        </div>
        <div class="tbl-wrap">
          <table class="tbl heatmap">
            <thead><tr><th>设备</th><th v-for="d in capDays" :key="d.date">{{ d.date.slice(5) }}</th></tr></thead>
            <tbody>
              <tr v-for="m in capMachines" :key="m">
                <td class="code">{{ m }}</td>
                <td v-for="d in capDays" :key="d.date" class="num">
                  <span class="cell" :class="heatClass(d.utilization[m] || 0)">{{ pct(d.utilization[m]) }}</span>
                </td>
              </tr>
              <tr v-if="!capMachines.length"><td :colspan="1 + capDays.length" class="empty">暂无产能数据</td></tr>
            </tbody>
          </table>
        </div>
        <div class="note">{{ capacity.summary?.basis || '' }}</div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.dispatch { display: flex; flex-direction: column; gap: 16px; }
.loading-wrap { display: flex; flex-direction: column; gap: 16px; }
.kpi-skeleton { padding: 16px; display: flex; flex-direction: column; gap: 11px; }

.kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.kpi {
  position: relative; padding: 15px 16px 14px; border-radius: var(--radius); overflow: hidden;
  transition: transform 0.26s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.2s ease, box-shadow 0.26s ease;
}
.kpi::before {
  content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
  background: linear-gradient(90deg, var(--accent), transparent 85%); opacity: 0.55; transition: opacity 0.2s ease;
}
.kpi.ok::before { background: linear-gradient(90deg, var(--ok), transparent 85%); }
.kpi.warn::before { background: linear-gradient(90deg, var(--warn), transparent 85%); }
.kpi.bad::before { background: linear-gradient(90deg, var(--bad), transparent 85%); }
.kpi:hover { transform: translateY(-3px); border-color: var(--line-strong); box-shadow: var(--shadow-lg); }
.kpi:hover::before { opacity: 1; }
.kpi > * { position: relative; }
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

.card-head { flex-wrap: wrap; }
.search { position: relative; width: 230px; margin-left: auto; }
.search-ico { position: absolute; left: 10px; top: 50%; transform: translateY(-50%); color: var(--text-4); pointer-events: none; }
.search .input { padding: 6px 28px 6px 30px; font-size: 12px; border-radius: 999px; }
.search-clear {
  position: absolute; right: 8px; top: 50%; transform: translateY(-50%); width: 18px; height: 18px;
  border: none; border-radius: 50%; background: var(--deep); color: var(--text-3); cursor: pointer;
  display: grid; place-items: center; padding: 0;
}
.search-clear:hover { background: var(--accent-wash); color: var(--accent); }

.tbl-wrap { padding: 12px 16px 6px; }
.code { color: var(--code); font-weight: 600; }
.empty { text-align: center; color: var(--text-4); padding: 22px 0 !important; }
.note { padding: 4px 18px 16px; color: var(--text-4); font-size: 11px; line-height: 1.6; }
.time-cell { color: var(--text-2); font-variant-numeric: tabular-nums; }
.time-cell :deep(svg) { color: var(--text-4); vertical-align: -2px; margin: 0 3px; }
b.ok { color: var(--ok); } b.warn { color: var(--warn); } b.bad { color: var(--bad); }

.oee { display: inline-flex; align-items: center; gap: 8px; }
.oee-bar { width: 50px; height: 5px; border-radius: 3px; background: var(--deep); overflow: hidden; display: inline-block; }
.oee-bar i { display: block; height: 100%; border-radius: 3px; animation: grow-x 0.8s cubic-bezier(0.16, 1, 0.3, 1) both; transform-origin: left; }
.oee-bar i.ok { background: var(--ok); } .oee-bar i.warn { background: var(--warn); } .oee-bar i.bad { background: var(--bad); }
@keyframes grow-x { from { transform: scaleX(0); } to { transform: scaleX(1); } }

.heat-legend { display: flex; align-items: center; gap: 10px; font-size: 10.5px; color: var(--text-4); }
.heat-legend span { display: inline-flex; align-items: center; gap: 4px; }
.heat-legend i { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
.heatmap .cell {
  display: inline-block; min-width: 54px; padding: 5px 8px; border-radius: 7px; text-align: center;
  font-variant-numeric: tabular-nums; font-weight: 500;
  transition: transform 0.18s var(--ease-spring), box-shadow 0.18s ease;
}
.heatmap .cell:hover { transform: scale(1.1); box-shadow: var(--shadow-sm); }
.cell.h0, .heat-legend i.h0 { background: color-mix(in srgb, var(--ok) 16%, transparent); color: var(--text-2); }
.cell.h1, .heat-legend i.h1 { background: color-mix(in srgb, var(--info) 28%, transparent); color: var(--text-bright); }
.cell.h2, .heat-legend i.h2 { background: color-mix(in srgb, var(--accent) 48%, transparent); color: #fff; }
.cell.h3, .heat-legend i.h3 { background: color-mix(in srgb, var(--warn) 62%, transparent); color: #1f1300; }
.cell.h4, .heat-legend i.h4 { background: color-mix(in srgb, var(--bad) 72%, transparent); color: #fff; }

@media (max-width: 900px) {
  .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .search { width: 100%; margin-left: 0; }
}
</style>
