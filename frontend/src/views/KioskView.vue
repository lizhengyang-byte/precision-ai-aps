<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useDataStore } from '@/store/modules/data'
import { useAuthStore } from '@/store/modules/auth'
import { fmt, pct } from '../utils'
import type { Kpis, Progress } from '../types'

const data = useDataStore()
const auth = useAuthStore()
const now = ref(new Date())
const error = ref('')

let clock: number
let timer: number

const kpis = computed(() => (data.current?.version?.metrics?.kpis || {}) as Kpis)
const progress = computed(() => (data.current?.progress || {}) as Progress)
const warnings = computed(() => data.warnings)

async function load() {
  try {
    await data.loadAll()
    error.value = ''
  } catch (e: any) {
    error.value = e?.response?.data?.detail || '加载失败'
  }
}

onMounted(async () => {
  if (!auth.isAuthed) await auth.loadMe()
  await load()
  clock = window.setInterval(() => (now.value = new Date()), 1000)
  timer = window.setInterval(load, 30000)
})

onBeforeUnmount(() => {
  window.clearInterval(clock)
  window.clearInterval(timer)
})

const stat = computed(() => [
  { label: '交期达成率', value: pct(kpis.value.on_time_rate ?? 0), tone: (kpis.value.on_time_rate ?? 0) >= 0.9 ? 'ok' : 'bad' },
  { label: '拖期订单', value: `${kpis.value.orders_late || 0} 单`, tone: kpis.value.orders_late ? 'bad' : 'ok' },
  { label: '任务完成率', value: pct(progress.value.progress_rate), tone: 'ok' },
  { label: '良品产出', value: `${progress.value.good_qty || 0} 件`, tone: 'ok' },
])
</script>

<template>
  <div class="kiosk">
    <header class="k-head">
      <div class="k-title">
        <div class="k-brand">精密加工排产</div>
        <div class="k-sub">车间电子看板 · 实时进度与交期预警</div>
      </div>
      <div class="k-clock">{{ now.toLocaleString('zh-CN', { hour12: false }) }}</div>
    </header>

    <div v-if="error" class="k-error">{{ error }}</div>

    <section class="k-stats">
      <div v-for="s in stat" :key="s.label" class="k-stat" :class="s.tone">
        <div class="k-stat-v">{{ s.value }}</div>
        <div class="k-stat-l">{{ s.label }}</div>
      </div>
    </section>

    <section class="k-warn">
      <div class="k-warn-col red">
        <div class="k-warn-head"><span class="dot"></span>红色预警 · {{ warnings?.summary.red || 0 }}</div>
        <div class="k-warn-body">
          <div v-for="w in warnings?.red.slice(0, 6)" :key="w.production_no" class="k-warn-row">
            <b>{{ w.production_no }}</b><span>{{ w.product }} × {{ w.qty }}</span><em>{{ w.reason }}</em>
          </div>
          <div v-if="!warnings?.red.length" class="k-empty">无</div>
        </div>
      </div>
      <div class="k-warn-col yellow">
        <div class="k-warn-head"><span class="dot"></span>黄色预警 · {{ warnings?.summary.yellow || 0 }}</div>
        <div class="k-warn-body">
          <div v-for="w in warnings?.yellow.slice(0, 6)" :key="w.production_no" class="k-warn-row">
            <b>{{ w.production_no }}</b><span>{{ w.product }} × {{ w.qty }}</span><em>{{ w.reason }}</em>
          </div>
          <div v-if="!warnings?.yellow.length" class="k-empty">无</div>
        </div>
      </div>
      <div class="k-warn-col orange">
        <div class="k-warn-head"><span class="dot"></span>齐套预警 · {{ warnings?.summary.orange || 0 }}</div>
        <div class="k-warn-body">
          <div v-for="w in warnings?.orange.slice(0, 6)" :key="w.production_no" class="k-warn-row">
            <b>{{ w.production_no }}</b><span>{{ w.product }} × {{ w.qty }}</span><em>{{ w.reason }}</em>
          </div>
          <div v-if="!warnings?.orange.length" class="k-empty">无</div>
        </div>
      </div>
    </section>

    <section class="k-progress">
      <div class="k-p-head">正在执行 / 待开工工序</div>
      <table class="k-tbl">
        <thead><tr><th>生产编号</th><th>工序</th><th>设备</th><th>人员</th><th>计划开始</th><th>计划结束</th><th>状态</th></tr></thead>
        <tbody>
          <tr v-for="a in data.current?.assignments.slice(0, 14)" :key="a.id">
            <td class="code">{{ a.production_no || a.order_code }}</td>
            <td>{{ a.op_name }}</td>
            <td>{{ a.machine_code }}</td>
            <td>{{ a.operator_code }}</td>
            <td>{{ fmt(a.start) }}</td>
            <td>{{ fmt(a.end) }}</td>
            <td>
              <span class="k-st" :class="a.status">{{ a.status === 'done' ? '已完工' : a.status === 'doing' ? '执行中' : '已排产' }}</span>
            </td>
          </tr>
          <tr v-if="!data.current?.assignments?.length"><td colspan="7" class="k-empty">暂无排产数据</td></tr>
        </tbody>
      </table>
    </section>
  </div>
</template>

<style scoped>
/* 电子屏固定深色，内部变量重定义为暗色，不受亮/暗主题影响 */
.kiosk {
  padding: 26px 30px 40px; min-height: 100%; display: flex; flex-direction: column; gap: 18px;
  --ink: #e7eef9; --muted: #92a6c2; --faint: #64778f;
  --line: #243450; --line-soft: #1c2a44; --ok: #34d399; --bad: #f26b6b; --warn: #f5b544;
}
.k-head { display: flex; justify-content: space-between; align-items: flex-end; }
.k-title .k-brand { font-size: 30px; font-weight: 750; letter-spacing: 1px; background: linear-gradient(90deg, #eaf2ff, #9fd0ff); -webkit-background-clip: text; background-clip: text; color: transparent; }
.k-title .k-sub { color: var(--muted); font-size: 13px; margin-top: 4px; }
.k-clock { font-size: 26px; font-variant-numeric: tabular-nums; color: #cfe2ff; font-weight: 600; }
.k-error { color: var(--bad); font-size: 14px; }

.k-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
.k-stat { background: linear-gradient(180deg, rgba(23,36,58,0.9), rgba(16,27,45,0.9)); border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px; }
.k-stat-v { font-size: 34px; font-weight: 700; font-variant-numeric: tabular-nums; }
.k-stat-l { color: var(--muted); font-size: 13px; margin-top: 6px; }
.k-stat.ok .k-stat-v { color: var(--ok); } .k-stat.bad .k-stat-v { color: var(--bad); }

.k-warn { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.k-warn-col { border-radius: 14px; border: 1px solid; padding: 14px 16px; background: rgba(11, 18, 32, 0.5); }
.k-warn-col.red { border-color: rgba(242, 107, 107, 0.4); }
.k-warn-col.yellow { border-color: rgba(245, 181, 68, 0.4); }
.k-warn-col.orange { border-color: rgba(251, 146, 60, 0.4); }
.k-warn-head { font-size: 15px; font-weight: 650; display: flex; align-items: center; gap: 9px; margin-bottom: 10px; }
.k-warn-head .dot { width: 10px; height: 10px; border-radius: 50%; background: currentColor; }
.k-warn-col.red .k-warn-head { color: #ffc4c4; }
.k-warn-col.yellow .k-warn-head { color: #ffe2a8; }
.k-warn-col.orange .k-warn-head { color: #ffd9a8; }
.k-warn-body { display: flex; flex-direction: column; gap: 6px; }
.k-warn-row { display: flex; gap: 10px; align-items: baseline; font-size: 13px; color: var(--muted); }
.k-warn-row b { color: #dbe7f7; }
.k-warn-row em { font-style: normal; color: var(--faint); font-size: 11px; }
.k-empty { color: var(--faint); font-size: 12px; padding: 4px 0; }

.k-progress { background: linear-gradient(180deg, rgba(23,36,58,0.85), rgba(16,27,45,0.85)); border: 1px solid var(--line); border-radius: 14px; padding: 16px 18px; }
.k-p-head { font-size: 15px; font-weight: 600; margin-bottom: 10px; }
.k-tbl { width: 100%; border-collapse: collapse; font-size: 13px; }
.k-tbl th, .k-tbl td { text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--line-soft); white-space: nowrap; }
.k-tbl th { color: var(--muted); font-weight: 500; font-size: 11px; }
.k-tbl .code { color: #cfe2ff; font-weight: 600; }
.k-st { font-size: 11px; padding: 2px 9px; border-radius: 999px; border: 1px solid var(--line-soft); color: var(--muted); }
.k-st.doing { color: #a5eaff; border-color: rgba(34, 211, 238, 0.35); background: rgba(34, 211, 238, 0.1); }
.k-st.done { color: #9ff0cf; border-color: rgba(52, 211, 153, 0.35); background: rgba(52, 211, 153, 0.1); }

@media (max-width: 900px) {
  .k-stats { grid-template-columns: repeat(2, 1fr); }
  .k-warn { grid-template-columns: 1fr; }
}
</style>
