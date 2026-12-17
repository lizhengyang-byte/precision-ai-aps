<script setup lang="ts">
import { computed } from 'vue'
import type { Feasibility } from '../../types'
import { fmt, pct } from '../../utils'
import { toneType } from '@/utils/tone'

const props = defineProps<{ data: Feasibility }>()

const summary = computed(() => props.data?.summary || { orders_total: 0, feasible: 0, infeasible: 0, on_time_rate: 0 })
const risk = computed(() =>
  (props.data?.orders || []).filter((o) => !o.feasible).slice().sort((a, b) => a.slack_minutes - b.slack_minutes).slice(0, 6),
)
const heat = computed(() => (props.data?.load_heatmap || []).slice().sort((a, b) => b.utilization - a.utilization).slice(0, 5))
const rate = computed(() => Number(summary.value.on_time_rate || 0))
const rateTone = computed(() => (rate.value >= 0.95 ? 'ok' : rate.value >= 0.8 ? 'warn' : 'bad'))
const slackText = (m: number) => (m >= 0 ? `余 ${(m / 1440).toFixed(1)} 天` : `缺 ${(-m / 1440).toFixed(1)} 天`)
</script>

<template>
  <div class="hero">
    <div class="hero-v wb-num" :class="`t-${rateTone}`">{{ pct(rate) }}</div>
    <div class="hero-text">
      <strong>交期可行率</strong>
      <span>无限产能测算 · {{ summary.orders_total }} 张订单</span>
    </div>
    <NTag :type="toneType(summary.infeasible ? 'bad' : 'ok')" size="small" round :bordered="false">{{ summary.infeasible ? `${summary.infeasible} 张不可行` : '全部可行' }}</NTag>
  </div>

  <div v-if="risk.length" class="rows">
    <div v-for="o in risk" :key="o.production_no" class="row">
      <NTag :type="toneType('bad')" size="small" round :bordered="false">不可行</NTag>
      <div class="row-text">
        <div class="row-top">
          <code>{{ o.production_no }}</code>
          <span class="row-prod">{{ o.product }} × {{ o.qty }}</span>
        </div>
        <div class="row-sub">交期 {{ fmt(o.due) }} · 理论完工 {{ fmt(o.theoretical_finish) }} · {{ slackText(o.slack_minutes) }}</div>
      </div>
    </div>
  </div>
  <div v-else class="ok"><SvgIcon icon="checkCircle" class="text-14px" />按当前负荷，所有订单都排得进交期</div>

  <div v-if="heat.length" class="block">
    <div class="block-title"><SvgIcon icon="gauge" class="text-12px" />工序负荷</div>
    <div v-for="h in heat" :key="h.process_type" class="meter">
      <span class="meter-code">{{ h.label || h.process_type }}</span>
      <span class="meter-bar"><i :class="h.level === '高' ? 'hi' : h.level === '中' ? 'mid' : 'lo'" :style="{ width: pct(Math.min(h.utilization, 1)) }"></i></span>
      <span class="meter-val wb-num">{{ pct(h.utilization) }}</span>
    </div>
  </div>
</template>

<style scoped>
.hero { display: flex; align-items: center; gap: 12px; }
.hero-v { font-size: 24px; font-weight: 750; line-height: 1; letter-spacing: 0.2px; }
.hero-text { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.hero-text strong { font-size: 12px; font-weight: 600; color: var(--text-bright); }
.hero-text span { font-size: 10.5px; color: var(--text-4); }
.t-ok { color: var(--ok); } .t-warn { color: var(--warn); } .t-bad { color: var(--bad); }
.ok { display: flex; align-items: center; gap: 7px; font-size: 11.5px; color: var(--ok); padding: 4px 0; }
.rows { display: flex; flex-direction: column; gap: 5px; }
.row { display: flex; align-items: flex-start; gap: 8px; padding: 6px 8px; border-radius: 9px; background: var(--bg-soft); border: 1px solid var(--line-soft); }
.row-text { min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.row-top { display: flex; align-items: center; gap: 7px; min-width: 0; }
.row-top code { font-family: var(--mono); font-size: 11px; font-weight: 600; color: var(--code); flex: none; }
.row-prod { font-size: 11.5px; color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.row-sub { font-size: 10.5px; color: var(--text-4); }
.block { display: flex; flex-direction: column; gap: 5px; }
.block-title { display: flex; align-items: center; gap: 5px; font-size: 10.5px; color: var(--text-4); }
.meter { display: grid; grid-template-columns: 86px 1fr 36px; align-items: center; gap: 8px; font-size: 11px; }
.meter-code { color: var(--text-3); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.meter-bar { height: 5px; border-radius: 4px; background: var(--bg-soft); overflow: hidden; }
.meter-bar i { display: block; height: 100%; border-radius: 4px; animation: grow-x 0.8s var(--ease-out) both; transform-origin: left; }
.meter-bar i.hi { background: linear-gradient(90deg, var(--bad), var(--warn)); }
.meter-bar i.mid { background: linear-gradient(90deg, var(--warn), var(--info)); }
.meter-bar i.lo { background: linear-gradient(90deg, var(--accent), var(--info)); }
.meter-val { text-align: right; font-size: 10.5px; color: var(--text-2); }
@keyframes grow-x { from { transform: scaleX(0); } to { transform: scaleX(1); } }
</style>
