<script setup lang="ts">
import { computed, ref } from 'vue'
import { contextData, ensureContextData } from './useContextData'
import { refKey, type ContextKind, type ContextRef } from './context'
import { fmtDate, fmt } from '../utils'

const props = defineProps<{ selected: ContextRef[] }>()
const emit = defineEmits<{ (e: 'pick', ref: ContextRef): void; (e: 'close'): void }>()

const TAB: Array<{ kind: ContextKind; label: string; icon: string }> = [
  { kind: 'order', label: '订单', icon: 'package' },
  { kind: 'machine', label: '设备', icon: 'factory' },
  { kind: 'worker', label: '人员', icon: 'user' },
]
const tab = ref<ContextKind>('order')
const query = ref('')
const refreshing = ref(false)

const picked = (r: ContextRef) => props.selected.some((s) => refKey(s) === refKey(r))

const versionRef = computed<ContextRef | null>(() => {
  const v = contextData.value?.version
  if (!v) return null
  const kpis = v.metrics?.kpis
  const rate = kpis?.on_time_rate != null ? `按期率 ${Math.round(kpis.on_time_rate * 100)}%` : ''
  return {
    kind: 'version',
    id: String(v.id),
    label: `#${v.id}`,
    detail: [`${fmtDate(v.created_at)} 排产`, v.solver, rate].filter(Boolean).join(' · '),
  }
})

const items = computed<ContextRef[]>(() => {
  const data = contextData.value
  if (!data) return []
  const q = query.value.trim().toLowerCase()
  const match = (...fields: Array<string | undefined>) =>
    !q || fields.some((f) => (f || '').toLowerCase().includes(q))

  if (tab.value === 'order') {
    return data.orders
      .filter((o) => match(o.code, o.product_name, o.customer, o.customer_order_no))
      .slice(0, 40)
      .map((o) => ({
        kind: 'order' as const,
        id: o.code,
        label: o.code,
        detail: `${o.product_name} × ${o.qty} · 交期 ${fmt(o.due_date)}${o.customer ? ' · ' + o.customer : ''}`,
      }))
  }
  if (tab.value === 'machine') {
    return data.machines
      .filter((m) => match(m.code, m.name, m.workshop, m.axis_type))
      .slice(0, 40)
      .map((m) => ({
        kind: 'machine' as const,
        id: m.code,
        label: m.code,
        detail: `${m.name} · ${m.workshop}${m.axis_type ? ' · ' + m.axis_type : ''}`,
      }))
  }
  return data.workers
    .filter((w) => match(w.code, w.name, w.workshop))
    .slice(0, 40)
    .map((w) => ({
      kind: 'worker' as const,
      id: w.name,
      label: w.name,
      detail: `${w.code} · ${w.workshop} · ${w.level} 级${w.machines_per_person > 1 ? ` · 看管 ${w.machines_per_person} 台` : ''}`,
    }))
})

async function reload() {
  refreshing.value = true
  try {
    await ensureContextData(true)
  } finally {
    refreshing.value = false
  }
}
</script>

<template>
  <div class="picker">
    <div class="picker-head">
      <div class="picker-tabs">
        <button v-for="t in TAB" :key="t.kind" class="picker-tab" :class="{ on: tab === t.kind }" @click="tab = t.kind">
          <SvgIcon :icon="t.icon" class="text-12px" />{{ t.label }}
        </button>
      </div>
      <NButton quaternary circle size="tiny" :loading="refreshing" title="刷新（排产后版本号会变）" @click="reload">
        <template #icon><SvgIcon icon="refresh" class="text-13px" /></template>
      </NButton>
    </div>

    <NInput v-model:value="query" size="small" clearable :placeholder="`搜索${TAB.find((t) => t.kind === tab)?.label}`">
      <template #prefix><SvgIcon icon="search" class="text-13px" /></template>
    </NInput>

    <!-- 当前版本：始终可选 -->
    <button v-if="versionRef" class="picker-item version" :class="{ on: picked(versionRef) }" @click="emit('pick', versionRef)">
      <span class="picker-ico"><SvgIcon icon="layers" class="text-13px" /></span>
      <span class="picker-text">
        <strong>当前版本 {{ versionRef.label }}</strong>
        <em>{{ versionRef.detail }}</em>
      </span>
      <SvgIcon v-if="picked(versionRef)" icon="check" class="text-13px picker-check" />
    </button>

    <div class="picker-list">
      <div v-if="!contextData" class="picker-none"><span class="wb-spin"></span>加载中…</div>
      <div v-else-if="!items.length" class="picker-none">没有匹配项</div>
      <button
        v-for="it in items"
        :key="refKey(it)"
        class="picker-item"
        :class="{ on: picked(it) }"
        :disabled="picked(it)"
        @click="emit('pick', it)"
      >
        <span class="picker-text">
          <strong>{{ it.label }}</strong>
          <em>{{ it.detail }}</em>
        </span>
        <SvgIcon v-if="picked(it)" icon="check" class="text-13px picker-check" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.picker { width: 340px; max-width: 86vw; padding: 6px; display: flex; flex-direction: column; gap: 7px; }
.picker-head { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
.picker-tabs { display: flex; gap: 2px; padding: 2px; border-radius: 9px; background: var(--bg-soft); }
.picker-tab {
  display: inline-flex; align-items: center; gap: 5px; height: 26px; padding: 0 10px; border: none; border-radius: 7px;
  background: transparent; color: var(--text-3); font: inherit; font-size: 12px; cursor: pointer;
  transition: color 0.14s ease, background 0.14s ease;
}
.picker-tab:hover { color: var(--text-bright); }
.picker-tab.on { background: var(--panel); color: var(--accent); font-weight: 600; box-shadow: var(--shadow-xs); }

.picker-list { max-height: 268px; overflow-y: auto; display: flex; flex-direction: column; gap: 1px; margin: 0 -4px; padding: 0 4px; }
.picker-list::-webkit-scrollbar { width: 6px; }
.picker-none { display: flex; align-items: center; justify-content: center; gap: 8px; padding: 18px 0; font-size: 11.5px; color: var(--text-4); }

.picker-item {
  display: flex; align-items: center; gap: 9px; width: 100%; padding: 6px 8px; text-align: left;
  border: none; border-radius: 8px; background: transparent; color: var(--text-2); font: inherit; cursor: pointer;
  transition: background 0.14s ease;
}
.picker-item:hover:not(:disabled) { background: var(--hover); }
.picker-item.version { background: var(--accent-wash); }
.picker-item.version:hover:not(:disabled) { background: color-mix(in srgb, var(--accent) 16%, transparent); }
.picker-item.on { cursor: default; opacity: 0.62; }
.picker-ico {
  width: 24px; height: 24px; flex: none; border-radius: 7px; display: grid; place-items: center;
  color: var(--accent); background: var(--panel); border: 1px solid var(--accent-ring);
}
.picker-text { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.picker-text strong { font-size: 12px; font-weight: 600; color: var(--text-bright); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.picker-text em {
  font-style: normal; font-size: 10.5px; color: var(--text-4); overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.picker-check { flex: none; color: var(--accent); }
</style>
