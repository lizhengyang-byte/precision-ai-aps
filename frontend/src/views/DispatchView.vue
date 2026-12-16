<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api, apiError } from '../api'
import { toast } from '../toast'
import { fmtDate, num, pct, shortTime } from '../utils'
import Pill from '../components/Pill.vue'

const dispatch = ref<any>(null)
const oee = ref<any>(null)
const capacity = ref<any>(null)
const planState = ref<any>(null)
const loading = ref(true)

const cards = computed(() => dispatch.value?.cards || [])
const oeeMachines = computed(() => oee.value?.machines || [])
const oeeOverall = computed(() => oee.value?.overall || {})
const capDays = computed(() => capacity.value?.days || [])
const capMachines = computed(() => capacity.value?.summary?.machines || [])

const statusLabel = computed(() => {
  const s = planState.value?.version?.status
  return s || '-'
})

const summary = computed(() => {
  const o = oeeOverall.value
  return [
    { label: '计划状态', value: statusLabel.value, tone: 'mute' },
    { label: '当班工序', value: `${dispatch.value?.summary?.tasks ?? 0} 道`, sub: `超时 ${dispatch.value?.summary?.overdue ?? 0} 道`, tone: '' },
    { label: '换型次数', value: `${dispatch.value?.summary?.changeovers ?? 0} 次`, sub: `派工日期 ${fmtDate(dispatch.value?.date)}`, tone: '' },
    { label: '整体 OEE', value: pct(o.oee), sub: `可用 ${pct(o.availability)} · 性能 ${pct(o.performance)} · 良品 ${pct(o.quality)}`, tone: (o.oee || 0) >= 0.7 ? 'ok' : (o.oee || 0) >= 0.5 ? 'warn' : 'bad' },
  ]
})

function taskTone(s: string) {
  return s === 'done' ? 'ok' : s === 'doing' ? 'info' : 'mute'
}

function heat(u: number) {
  if (u >= 0.9) return 'rgba(242,107,107,0.8)'
  if (u >= 0.75) return 'rgba(245,181,68,0.75)'
  if (u >= 0.5) return 'rgba(79,140,255,0.65)'
  if (u >= 0.25) return 'rgba(34,211,238,0.45)'
  return 'rgba(52,211,153,0.22)'
}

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
    <div v-if="loading" class="loading">正在加载派工与 OEE 数据…</div>

    <template v-else>
      <div class="kpis">
        <div v-for="c in summary" :key="c.label" class="kpi card">
          <div class="label">{{ c.label }}</div>
          <div class="value" :class="c.tone">{{ c.value }}</div>
          <div class="sub">{{ c.sub }}</div>
        </div>
      </div>

      <section class="card">
        <div class="card-head">
          <h2>当日派工单</h2>
          <span class="card-title-sub">按设备排序 · 标注换型与冻结</span>
        </div>
        <div class="tbl-wrap">
          <table class="tbl">
            <thead><tr><th>设备</th><th>订单</th><th>工序</th><th>人员</th><th>时间</th><th>数量</th><th>换型</th><th>冻结</th><th>状态</th></tr></thead>
            <tbody>
              <tr v-for="c in cards" :key="c.id">
                <td class="code">{{ c.machine }}</td>
                <td>{{ c.order_code }}</td>
                <td>{{ c.op_name }}</td>
                <td>{{ c.operator }}</td>
                <td>{{ shortTime(c.start) }} → {{ shortTime(c.end) }}</td>
                <td class="num">{{ c.quantity }}</td>
                <td><Pill :tone="c.changeover ? 'warn' : 'mute'">{{ c.changeover ? '需换型' : '连续' }}</Pill></td>
                <td><Pill :tone="c.frozen ? 'ok' : 'mute'">{{ c.frozen ? '已冻结' : '可重排' }}</Pill></td>
                <td><Pill :tone="taskTone(c.status)">{{ c.status }}</Pill></td>
              </tr>
              <tr v-if="!cards.length"><td colspan="9" class="empty">当班无派工</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="card">
        <div class="card-head">
          <h2>设备 OEE</h2>
          <span class="card-title-sub">可用率 × 性能率 × 良品率</span>
        </div>
        <div class="tbl-wrap">
          <table class="tbl">
            <thead><tr><th>设备</th><th>可用率</th><th>性能率</th><th>良品率</th><th>OEE</th><th>计划工时</th><th>停机</th></tr></thead>
            <tbody>
              <tr v-for="m in oeeMachines" :key="m.machine">
                <td class="code">{{ m.machine }}</td>
                <td class="num">{{ pct(m.availability) }}</td>
                <td class="num">{{ pct(m.performance) }}</td>
                <td class="num">{{ pct(m.quality) }}</td>
                <td class="num"><b :class="m.oee >= 0.7 ? 'ok' : m.oee >= 0.5 ? 'warn' : 'bad'">{{ pct(m.oee) }}</b></td>
                <td class="num">{{ m.scheduled_hours }}h</td>
                <td class="num">{{ m.downtime_hours }}h</td>
              </tr>
              <tr v-if="!oeeMachines.length"><td colspan="7" class="empty">暂无 OEE 数据</td></tr>
            </tbody>
          </table>
        </div>
        <div class="note">{{ oee.basis || '' }}</div>
      </section>

      <section class="card">
        <div class="card-head">
          <h2>未来 7 天产能负荷</h2>
          <span class="card-title-sub">颜色越深负荷越高</span>
        </div>
        <div class="tbl-wrap">
          <table class="tbl heatmap">
            <thead><tr><th>设备</th><th v-for="d in capDays" :key="d.date">{{ d.date.slice(5) }}</th></tr></thead>
            <tbody>
              <tr v-for="m in capMachines" :key="m">
                <td class="code">{{ m }}</td>
                <td v-for="d in capDays" :key="d.date" class="num">
                  <span class="cell" :style="{ background: heat(d.utilization[m] || 0) }">{{ pct(d.utilization[m]) }}</span>
                </td>
              </tr>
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
.loading { color: var(--text-3); padding: 30px 0; text-align: center; }

.kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.kpi {
  position: relative; padding: 16px; border-radius: var(--radius); overflow: hidden;
  transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
}
.kpi::before { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, var(--accent-wash), transparent 60%); opacity: 0; transition: opacity 0.18s ease; }
.kpi:hover { transform: translateY(-2px); border-color: var(--line-strong); box-shadow: var(--shadow-pop); }
.kpi:hover::before { opacity: 1; }
.kpi > * { position: relative; }
.kpi .label { color: var(--text-3); font-size: 12px; }
.kpi .value { font-size: 26px; font-weight: 700; margin: 9px 0 5px; font-variant-numeric: tabular-nums; color: var(--text-bright); }
.kpi .value.ok { color: var(--ok); } .kpi .value.warn { color: var(--warn); } .kpi .value.bad { color: var(--bad); }
.kpi .sub { color: var(--text-4); font-size: 11px; }

.tbl-wrap { padding: 12px 16px 6px; }
.code { color: var(--code); font-weight: 600; }
.empty { text-align: center; color: var(--text-4); padding: 22px 0 !important; }
.note { padding: 4px 18px 16px; color: var(--text-4); font-size: 11px; line-height: 1.6; }
b.ok { color: var(--ok); } b.warn { color: var(--warn); } b.bad { color: var(--bad); }

.heatmap .cell { display: inline-block; min-width: 52px; padding: 4px 8px; border-radius: 7px; color: var(--text-bright); text-align: center; font-variant-numeric: tabular-nums; }

@media (max-width: 900px) {
  .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
