<script setup lang="ts">
import { computed } from 'vue'
import type { Radar, RadarRisk } from '../../types'
import { pct } from '../../utils'
import { toneType } from '@/utils/tone'

const props = defineProps<{ data: Radar }>()

const warnTone = (w?: string) => (w === '红' ? 'bad' : w === '黄' ? 'warn' : w === '橙' ? 'orange' : 'ok') as const
const levelTone = (l: string) => (l === '高' ? 'bad' : l === '中' ? 'warn' : 'ok') as const

const risks = computed<RadarRisk[]>(() => (props.data?.risks || []).slice(0, 6))
const high = computed(() => (props.data?.risks || []).filter((r) => r.level === '高').length)
const mid = computed(() => (props.data?.risks || []).filter((r) => r.level === '中').length)
const bottlenecks = computed(() => (props.data?.bottleneck || []).slice(0, 3))
const suggestions = computed(() => (props.data?.suggestions || []).slice(0, 2))
</script>

<template>
  <div class="counts">
    <div class="count" :class="{ zero: !high }">
      <span class="count-n wb-num" :class="{ 't-bad': high }">{{ high }}</span>
      <span class="count-l">高风险</span>
    </div>
    <div class="count" :class="{ zero: !mid }">
      <span class="count-n wb-num" :class="{ 't-warn': mid }">{{ mid }}</span>
      <span class="count-l">中风险</span>
    </div>
    <div class="count">
      <span class="count-n wb-num">{{ data?.risks?.length ?? 0 }}</span>
      <span class="count-l">在评订单</span>
    </div>
  </div>

  <div v-if="!risks.length" class="ok"><SvgIcon icon="checkCircle" class="text-14px" />暂无订单风险</div>

  <div v-else class="rows">
    <div v-for="r in risks" :key="r.order_id + r.order_code" class="row">
      <NTag :type="toneType(r.warn_level && r.warn_level !== '—' ? warnTone(r.warn_level) : levelTone(r.level))" size="small" round :bordered="false">
        {{ r.warn_level && r.warn_level !== '—' ? r.warn_level : r.level }}
      </NTag>
      <div class="row-text">
        <div class="row-top">
          <code>{{ r.order_code }}</code>
          <span v-if="r.dominant_resource" class="row-res">{{ r.dominant_resource }}</span>
        </div>
        <div class="row-sub">{{ r.reason }}</div>
      </div>
    </div>
  </div>

  <div v-if="bottlenecks.length" class="block">
    <div class="block-title"><SvgIcon icon="gauge" class="text-12px" />瓶颈设备</div>
    <div v-for="b in bottlenecks" :key="b.code" class="meter">
      <span class="meter-code">{{ b.code }}</span>
      <span class="meter-bar"><i :class="b.level === '高' ? 'hi' : b.level === '中' ? 'mid' : 'lo'" :style="{ width: pct(b.utilization) }"></i></span>
      <span class="meter-val wb-num" :class="b.level === '高' ? 't-bad' : b.level === '中' ? 't-warn' : 't-ok'">{{ pct(b.utilization) }}</span>
    </div>
  </div>

  <div v-if="suggestions.length" class="block">
    <div v-for="s in suggestions" :key="s" class="sugg">
      <SvgIcon icon="chevronRight" class="text-11px" /><span>{{ s }}</span>
    </div>
  </div>
</template>

<style scoped>
.counts { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }
.count {
  display: flex; flex-direction: column; gap: 1px; padding: 6px 9px; border-radius: 9px;
  background: var(--bg-soft); border: 1px solid var(--line-soft);
}
.count.zero { opacity: 0.6; }
.count-n { font-size: 16px; font-weight: 700; color: var(--text-bright); line-height: 1.25; }
.count-l { font-size: 10px; color: var(--text-4); white-space: nowrap; }
.t-bad { color: var(--bad); } .t-warn { color: var(--warn); } .t-ok { color: var(--ok); }
.ok { display: flex; align-items: center; gap: 7px; font-size: 11.5px; color: var(--ok); padding: 4px 0; }
.rows { display: flex; flex-direction: column; gap: 5px; }
.row { display: flex; align-items: flex-start; gap: 8px; padding: 6px 8px; border-radius: 9px; background: var(--bg-soft); border: 1px solid var(--line-soft); }
.row-text { min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.row-top { display: flex; align-items: center; gap: 7px; }
.row-top code { font-family: var(--mono); font-size: 11px; font-weight: 600; color: var(--code); }
.row-res { font-size: 10px; color: var(--text-4); }
.row-sub { font-size: 10.5px; color: var(--text-3); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.block { display: flex; flex-direction: column; gap: 5px; }
.block-title { display: flex; align-items: center; gap: 5px; font-size: 10.5px; color: var(--text-4); }
.meter { display: flex; align-items: center; gap: 8px; font-size: 11px; }
.meter-code { flex: none; width: 92px; font-family: var(--mono); font-size: 10.5px; color: var(--code); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.meter-bar { flex: 1; height: 5px; border-radius: 4px; background: var(--bg-soft); overflow: hidden; }
.meter-bar i { display: block; height: 100%; border-radius: 4px; animation: grow-x 0.8s var(--ease-out) both; transform-origin: left; }
.meter-bar i.hi { background: linear-gradient(90deg, var(--bad), var(--warn)); }
.meter-bar i.mid { background: linear-gradient(90deg, var(--warn), var(--info)); }
.meter-bar i.lo { background: linear-gradient(90deg, var(--accent), var(--info)); }
.meter-val { flex: none; width: 36px; text-align: right; font-size: 10.5px; }
.sugg { display: flex; align-items: flex-start; gap: 4px; font-size: 11px; line-height: 1.6; color: var(--text-3); }
.sugg :deep(svg) { flex: none; margin-top: 4px; color: var(--accent); }
@keyframes grow-x { from { transform: scaleX(0); } to { transform: scaleX(1); } }
</style>
