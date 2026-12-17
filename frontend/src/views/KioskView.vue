<script setup lang="ts">
import { computed, h, onBeforeUnmount, onMounted, ref } from 'vue'
import { NTag, type DataTableColumns } from 'naive-ui'
import { useDataStore } from '@/store/modules/data'
import { useAuthStore } from '@/store/modules/auth'
import { fmt, pct } from '../utils'
import type { Assignment, Kpis, Progress, WarningItem } from '../types'

const data = useDataStore()
const auth = useAuthStore()
const now = ref(new Date())
const error = ref('')

let clock: number
let timer: number

const kpis = computed(() => (data.current?.version?.metrics?.kpis || {}) as Kpis)
const progress = computed(() => (data.current?.progress || {}) as Progress)
const warnings = computed(() => data.warnings)
const assignments = computed(() => data.current?.assignments.slice(0, 14) || [])

const stat = computed(() => [
  { label: '交期达成率', value: pct(kpis.value.on_time_rate ?? 0), icon: 'target', type: (kpis.value.on_time_rate ?? 0) >= 0.9 ? 'success' : 'error' },
  { label: '拖期订单', value: `${kpis.value.orders_late || 0} 单`, icon: 'alert', type: kpis.value.orders_late ? 'error' : 'success' },
  { label: '任务完成率', value: pct(progress.value.progress_rate), icon: 'activity', type: 'info' },
  { label: '良品产出', value: `${progress.value.good_qty || 0} 件`, icon: 'package', type: 'success' },
])

const warningGroups = computed(() => [
  { key: 'red', title: '红色预警', type: 'error' as const, rows: warnings.value?.red || [] },
  { key: 'yellow', title: '黄色预警', type: 'warning' as const, rows: warnings.value?.yellow || [] },
  { key: 'orange', title: '齐套预警', type: 'info' as const, rows: warnings.value?.orange || [] },
])

const statusText: Record<string, string> = { done: '已完工', doing: '执行中', planned: '已排产' }
const statusType = (status: string) => status === 'done' ? 'success' : status === 'doing' ? 'info' : 'default'

const columns: DataTableColumns<Assignment> = [
  { title: '生产编号', key: 'production_no', width: 140, render: (row) => h('span', { class: 'production-code' }, row.production_no || row.order_code) },
  { title: '工序', key: 'op_name', minWidth: 110 },
  { title: '设备', key: 'machine_code', width: 110 },
  { title: '人员', key: 'operator_code', width: 110 },
  { title: '计划开始', key: 'start', width: 120, render: (row) => fmt(row.start) },
  { title: '计划结束', key: 'end', width: 120, render: (row) => fmt(row.end) },
  { title: '状态', key: 'status', width: 96, render: (row) => h(NTag, { size: 'small', type: statusType(row.status), bordered: false }, () => statusText[row.status] || row.status) },
]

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
</script>

<template>
  <div class="kiosk">
    <NSpace vertical :size="16">
      <NCard :bordered="false" class="kiosk-hero">
        <div class="k-head">
          <div class="k-title">
            <div class="k-brand"><SvgIcon icon="factory" />精密加工排产</div>
            <div class="k-sub">车间电子看板 · 实时进度与交期预警</div>
          </div>
          <div class="k-clock">
            <SvgIcon icon="clock" />
            <span>{{ now.toLocaleString('zh-CN', { hour12: false }) }}</span>
          </div>
        </div>
      </NCard>

      <NAlert v-if="error" type="error" :show-icon="true">{{ error }}</NAlert>

      <NGrid cols="1 s:2 l:4" responsive="screen" :x-gap="14" :y-gap="14">
        <NGridItem v-for="s in stat" :key="s.label">
          <NCard :bordered="false" class="k-stat">
            <div class="k-stat-head">
              <span class="k-stat-icon" :class="s.type"><SvgIcon :icon="s.icon" /></span>
              <span class="k-stat-label">{{ s.label }}</span>
            </div>
            <div class="k-stat-value" :class="s.type">{{ s.value }}</div>
          </NCard>
        </NGridItem>
      </NGrid>

      <NGrid cols="1 l:3" responsive="screen" :x-gap="14" :y-gap="14">
        <NGridItem v-for="group in warningGroups" :key="group.key">
          <NCard :bordered="false" class="k-warning" :class="group.key">
            <template #header>
              <div class="k-warning-title">
                <span class="k-warning-dot"></span>
                <span>{{ group.title }}</span>
              </div>
            </template>
            <template #header-extra>
              <NTag :type="group.type" size="small" round :bordered="false">{{ group.rows.length }} 项</NTag>
            </template>
            <NScrollbar class="k-warning-scroll">
              <div v-if="group.rows.length" class="k-warning-list">
                <div v-for="(w: WarningItem) in group.rows.slice(0, 6)" :key="w.production_no" class="k-warning-row">
                  <div class="k-warning-main">
                    <strong>{{ w.production_no }}</strong>
                    <span>{{ w.product }} × {{ w.qty }}</span>
                  </div>
                  <div class="k-warning-reason">{{ w.reason }}</div>
                </div>
              </div>
              <NEmpty v-else description="暂无预警" size="small" />
            </NScrollbar>
          </NCard>
        </NGridItem>
      </NGrid>

      <NCard :bordered="false" class="k-progress" title="正在执行 / 待开工工序">
        <template #header-extra>
          <NTag size="small" :bordered="false">前 {{ assignments.length }} 项</NTag>
        </template>
        <NDataTable
          :columns="columns"
          :data="assignments"
          :row-key="(row: Assignment) => row.id"
          :bordered="false"
          :single-line="false"
          :scroll-x="900"
          size="small"
        />
      </NCard>
    </NSpace>
  </div>
</template>

<style scoped>
/* 与 Dashboard 一致：全部使用全局语义 token，亮/暗/跟随系统自动适配。 */
.kiosk { min-height: 100%; color: var(--ink); }
.kiosk :deep(.n-card) { border-radius: 12px; box-shadow: var(--shadow-xs); }
.kiosk :deep(.n-card-header) { padding-bottom: 12px; }

.kiosk-hero { background: linear-gradient(110deg, var(--accent-wash), var(--panel) 65%); }
.k-head { display: flex; justify-content: space-between; align-items: center; gap: 24px; }
.k-brand { display: flex; align-items: center; gap: 10px; font-size: 26px; font-weight: 750; color: var(--text-bright); }
.k-brand :deep(svg) { color: var(--accent); font-size: 28px; }
.k-sub { margin-top: 6px; color: var(--text-3); font-size: 13px; }
.k-clock { display: flex; align-items: center; gap: 8px; font-size: 22px; font-weight: 600; font-variant-numeric: tabular-nums; color: var(--accent); white-space: nowrap; }

.k-stat-head { display: flex; align-items: center; gap: 9px; }
.k-stat-icon { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 8px; font-size: 17px; }
.k-stat-icon.success { color: var(--ok); background: color-mix(in srgb, var(--ok) 12%, transparent); }
.k-stat-icon.error { color: var(--bad); background: color-mix(in srgb, var(--bad) 12%, transparent); }
.k-stat-icon.info { color: var(--info); background: color-mix(in srgb, var(--info) 12%, transparent); }
.k-stat-label { font-size: 13px; color: var(--text-3); }
.k-stat-value { margin-top: 14px; font-size: 34px; line-height: 1.2; font-weight: 700; font-variant-numeric: tabular-nums; }
.k-stat-value.success { color: var(--ok); }
.k-stat-value.error { color: var(--bad); }
.k-stat-value.info { color: var(--info); }

.k-warning { border-top: 3px solid transparent !important; }
.k-warning.red { border-top-color: var(--bad) !important; }
.k-warning.yellow { border-top-color: var(--warn) !important; }
.k-warning.orange { border-top-color: var(--info) !important; }
.k-warning-title { display: flex; align-items: center; gap: 8px; }
.k-warning-dot { width: 8px; height: 8px; border-radius: 50%; background: currentColor; }
.red .k-warning-title { color: var(--bad); }
.yellow .k-warning-title { color: var(--warn); }
.orange .k-warning-title { color: var(--info); }
.k-warning-scroll { max-height: 220px; }
.k-warning-list { display: flex; flex-direction: column; gap: 4px; }
.k-warning-row { padding: 9px 10px; border-radius: 8px; background: var(--deep); }
.k-warning-main { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.k-warning-main strong { color: var(--text-bright); font-size: 13px; }
.k-warning-main span { color: var(--text-3); font-size: 12px; white-space: nowrap; }
.k-warning-reason { margin-top: 4px; color: var(--text-3); font-size: 11px; }
.production-code { color: var(--code); font-weight: 600; }

@media (max-width: 760px) {
  .k-head { align-items: flex-start; flex-direction: column; gap: 12px; }
  .k-brand { font-size: 22px; }
  .k-clock { font-size: 17px; }
}
</style>
