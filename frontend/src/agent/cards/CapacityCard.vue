<script setup lang="ts">
import { computed } from 'vue'
import { pct } from '../../utils'

interface CapacityDay {
  date: string
  utilization: Record<string, number>
}

const props = defineProps<{ data: any }>()

const days = computed<CapacityDay[]>(() => props.data?.days || [])
const peak = computed(() => Number(props.data?.summary?.peak || 0))

const rows = computed(() =>
  days.value.map((d) => {
    const util = d.utilization || {}
    const entries = Object.entries(util)
    const [machine, value] = entries.length ? entries.reduce((a, b) => (b[1] > a[1] ? b : a)) : ['-', 0]
    const avg = entries.length ? entries.reduce((n, [, v]) => n + v, 0) / entries.length : 0
    return { date: String(d.date).slice(5), machine, value, avg, top: entries.slice().sort((a, b) => b[1] - a[1]).slice(0, 3) }
  }),
)

const tone = (v: number) => (v >= 1 ? 'bad' : v >= 0.85 ? 'warn' : 'ok')
</script>

<template>
  <div class="hero">
    <div class="hero-v wb-num" :class="`t-${tone(peak)}`">{{ pct(peak) }}</div>
    <div class="hero-text">
      <strong>峰值负荷</strong>
      <span>{{ peak >= 1 ? '已满载，插单会推迟其他订单' : peak >= 0.85 ? '接近满载，建议预留缓冲' : '产能有余量' }}</span>
    </div>
  </div>

  <div v-if="rows.length" class="days">
    <NTooltip v-for="r in rows" :key="r.date" placement="bottom">
      <template #trigger>
        <div class="day">
          <span class="day-d wb-num">{{ r.date }}</span>
          <span class="day-bar">
            <i :class="`t-${tone(r.value)}`" :style="{ width: pct(Math.min(r.value, 1)) }"></i>
          </span>
          <span class="day-v wb-num" :class="`t-${tone(r.value)}`">{{ pct(r.value) }}</span>
          <span class="day-m">{{ r.machine }}</span>
        </div>
      </template>
      {{ r.top.map(([m, v]) => `${m} ${pct(v)}`).join(' · ') }}
    </NTooltip>
  </div>
  <div v-else class="none">还没有排产版本。</div>

  <div v-if="data?.summary?.basis" class="basis">{{ data.summary.basis }}</div>
</template>

<style scoped>
.hero { display: flex; align-items: center; gap: 12px; }
.hero-v { font-size: 24px; font-weight: 750; line-height: 1; letter-spacing: 0.2px; }
.hero-text { min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.hero-text strong { font-size: 12px; font-weight: 600; color: var(--text-bright); }
.hero-text span { font-size: 10.5px; color: var(--text-4); }
.t-ok { color: var(--ok); } .t-warn { color: var(--warn); } .t-bad { color: var(--bad); }
.days { display: flex; flex-direction: column; gap: 5px; }
.day { display: grid; grid-template-columns: 38px 1fr 36px 86px; align-items: center; gap: 7px; font-size: 11px; }
.day-d { color: var(--text-3); }
.day-bar { height: 6px; border-radius: 4px; background: var(--bg-soft); overflow: hidden; }
.day-bar i { display: block; height: 100%; border-radius: 4px; animation: grow-x 0.8s var(--ease-out) both; transform-origin: left; }
.day-bar i.t-ok { background: var(--ok); }
.day-bar i.t-warn { background: var(--warn); }
.day-bar i.t-bad { background: var(--bad); }
.day-v { text-align: right; font-weight: 600; }
.day-m { font-family: var(--mono); font-size: 10px; color: var(--text-4); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.none { font-size: 11.5px; color: var(--text-4); }
.basis { font-size: 10px; color: var(--text-4); line-height: 1.5; }
@keyframes grow-x { from { transform: scaleX(0); } to { transform: scaleX(1); } }
</style>
