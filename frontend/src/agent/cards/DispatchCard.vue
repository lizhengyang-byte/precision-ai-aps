<script setup lang="ts">
import { computed } from 'vue'
import { fmt } from '../../utils'
import { toneType } from '@/utils/tone'

interface DispatchCard {
  id: number
  machine: string
  order_code: string
  op_name: string
  seq: number
  operator: string
  quantity: number
  good_qty: number
  start: string
  end: string
  status: string
  changeover: boolean
}

const props = defineProps<{ data: any }>()

const summary = computed(() => props.data?.summary || { tasks: 0, overdue: 0, changeovers: 0 })
const cards = computed<DispatchCard[]>(() => props.data?.cards || [])
const machines = computed(() => props.data?.machines || [])

const now = Date.now()
const isOverdue = (c: DispatchCard) => c.status !== 'done' && new Date(c.end).getTime() < now
const stateOf = (c: DispatchCard) => (c.status === 'done' ? 'done' : c.status === 'doing' ? 'doing' : 'planned')
const STATE_LABEL: Record<string, string> = { done: '已完工', doing: '加工中', planned: '待开工' }
const STATE_TONE: Record<string, 'ok' | 'info' | 'mute'> = { done: 'ok', doing: 'info', planned: 'mute' }

const timeOf = (iso: string) => fmt(iso)?.slice(6) || ''

/** 优先列出逾期与加工中的，再按开工时间补足 */
const rows = computed(() =>
  cards.value
    .slice()
    .sort((a, b) => {
      const rank = (c: DispatchCard) => (isOverdue(c) ? 0 : stateOf(c) === 'doing' ? 1 : stateOf(c) === 'planned' ? 2 : 3)
      return rank(a) - rank(b) || a.start.localeCompare(b.start)
    })
    .slice(0, 7),
)
</script>

<template>
  <div class="stats">
    <div class="stat"><span class="stat-v wb-num">{{ summary.tasks }}</span><span class="stat-l">今日工序</span></div>
    <div class="stat"><span class="stat-v wb-num" :class="{ 't-bad': summary.overdue }">{{ summary.overdue }}</span><span class="stat-l">逾期</span></div>
    <div class="stat"><span class="stat-v wb-num">{{ summary.changeovers ?? 0 }}</span><span class="stat-l">换型</span></div>
    <div class="stat"><span class="stat-v wb-num">{{ machines.length }}</span><span class="stat-l">开动设备</span></div>
  </div>

  <div v-if="!rows.length" class="ok"><SvgIcon icon="checkCircle" class="text-14px" />今天没有排到工序</div>

  <div v-else class="rows">
    <div v-for="c in rows" :key="c.id" class="row" :class="{ late: isOverdue(c) }">
      <span class="row-time wb-num">{{ timeOf(c.start) }}</span>
      <div class="row-text">
        <div class="row-top">
          <code>{{ c.machine }}</code>
          <span class="row-op">{{ c.op_name }}</span>
        </div>
        <div class="row-sub">
          <span>{{ c.order_code }}</span>
          <span>· {{ c.operator || '未派工' }}</span>
          <span v-if="c.changeover">· 换型</span>
        </div>
      </div>
      <NTag :type="toneType(isOverdue(c) ? 'bad' : STATE_TONE[stateOf(c)])" size="small" round :bordered="false">{{ isOverdue(c) ? '逾期' : STATE_LABEL[stateOf(c)] }}</NTag>
    </div>
    <div v-if="cards.length > rows.length" class="more">共 {{ cards.length }} 道工序，列出优先关注的 {{ rows.length }} 道</div>
  </div>
</template>

<style scoped>
.stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; }
.stat { display: flex; flex-direction: column; gap: 1px; padding: 7px 8px; border-radius: 9px; background: var(--bg-soft); border: 1px solid var(--line-soft); }
.stat-v { font-size: 16px; font-weight: 700; color: var(--text-bright); line-height: 1.25; }
.stat-l { font-size: 10px; color: var(--text-4); white-space: nowrap; }
.t-bad { color: var(--bad); }
.ok { display: flex; align-items: center; gap: 7px; font-size: 11.5px; color: var(--ok); padding: 4px 0; }
.rows { display: flex; flex-direction: column; gap: 4px; }
.row {
  display: flex; align-items: center; gap: 9px; padding: 6px 8px; border-radius: 9px;
  background: var(--bg-soft); border: 1px solid var(--line-soft);
}
.row.late { border-color: color-mix(in srgb, var(--bad) 32%, transparent); }
.row-time { flex: none; font-size: 11px; font-weight: 600; color: var(--text-3); }
.row-text { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.row-top { display: flex; align-items: center; gap: 7px; min-width: 0; }
.row-top code { font-family: var(--mono); font-size: 10.5px; color: var(--code); flex: none; }
.row-op { font-size: 11.5px; color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.row-sub { display: flex; gap: 4px; font-size: 10.5px; color: var(--text-4); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.more { font-size: 10.5px; color: var(--text-4); text-align: center; padding-top: 2px; }
</style>
