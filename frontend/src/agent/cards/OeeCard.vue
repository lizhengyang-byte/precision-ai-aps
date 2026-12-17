<script setup lang="ts">
import { computed } from 'vue'
import { pct } from '../../utils'
import RingProgress from '../../components/common/RingProgress.vue'

const props = defineProps<{ data: any }>()

const overall = computed(() => props.data?.overall || {})
const machines = computed(() => (props.data?.machines || []).slice().sort((a: any, b: any) => a.oee - b.oee))
const value = computed(() => Number(overall.value.oee || 0))
const tone = computed(() => (value.value >= 0.75 ? 'ok' : value.value >= 0.6 ? 'warn' : 'bad'))
const parts = computed(() => [
  { label: '可用率', v: overall.value.availability },
  { label: '性能率', v: overall.value.performance },
  { label: '良品率', v: overall.value.quality },
])
</script>

<template>
  <div v-if="!overall.oee && overall.oee !== 0" class="none">{{ data?.basis || '暂无 OEE 数据' }}</div>
  <template v-else>
    <div class="hero">
      <RingProgress :value="value" :size="58" :stroke="6" :tone="tone" />
      <div class="parts">
        <div v-for="p in parts" :key="p.label" class="part">
          <span class="part-l">{{ p.label }}</span>
          <span class="part-bar"><i :style="{ width: pct(p.v) }"></i></span>
          <span class="part-v wb-num">{{ pct(p.v) }}</span>
        </div>
      </div>
    </div>

    <div class="rows">
      <div v-for="m in machines.slice(0, 6)" :key="m.machine" class="row">
        <code>{{ m.machine }}</code>
        <span class="row-bar"><i :class="m.oee >= 0.75 ? 'ok' : m.oee >= 0.6 ? 'warn' : 'bad'" :style="{ width: pct(m.oee) }"></i></span>
        <span class="row-v wb-num">{{ pct(m.oee) }}</span>
      </div>
      <div v-if="machines.length > 6" class="more">共 {{ machines.length }} 台，列出 OEE 最低的 6 台</div>
    </div>
  </template>
</template>

<style scoped>
.none { font-size: 11.5px; color: var(--text-4); }
.hero { display: flex; align-items: center; gap: 12px; }
.parts { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px; }
.part { display: grid; grid-template-columns: 40px 1fr 36px; align-items: center; gap: 7px; font-size: 10.5px; }
.part-l { color: var(--text-4); }
.part-bar, .row-bar { height: 5px; border-radius: 4px; background: var(--bg-soft); overflow: hidden; }
.part-bar i { display: block; height: 100%; border-radius: 4px; background: var(--accent); animation: grow-x 0.8s var(--ease-out) both; transform-origin: left; }
.part-v { text-align: right; color: var(--text-2); }
.rows { display: flex; flex-direction: column; gap: 4px; }
.row { display: grid; grid-template-columns: 96px 1fr 36px; align-items: center; gap: 8px; font-size: 11px; }
.row code { font-family: var(--mono); font-size: 10.5px; color: var(--code); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.row-bar i { display: block; height: 100%; border-radius: 4px; animation: grow-x 0.8s var(--ease-out) both; transform-origin: left; }
.row-bar i.ok { background: var(--ok); } .row-bar i.warn { background: var(--warn); } .row-bar i.bad { background: var(--bad); }
.row-v { text-align: right; color: var(--text-2); }
.more { font-size: 10px; color: var(--text-4); text-align: center; }
@keyframes grow-x { from { transform: scaleX(0); } to { transform: scaleX(1); } }
</style>
