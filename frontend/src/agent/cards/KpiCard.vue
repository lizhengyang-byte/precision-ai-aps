<script setup lang="ts">
import { computed } from 'vue'
import type { Kpis, Progress, VersionMeta } from '../../types'
import { fmt, pct } from '../../utils'
import { strategyLabel } from '../toolMeta'
import RingProgress from '../../components/common/RingProgress.vue'
import { toneType } from '@/utils/tone'

const props = defineProps<{ data: any }>()

const version = computed<VersionMeta | null>(() => props.data?.version?.id ? props.data.version : null)
const kpis = computed<Partial<Kpis>>(() => props.data?.kpis || {})
const progress = computed<Partial<Progress>>(() => props.data?.progress || {})
const rate = computed(() => Number(kpis.value.on_time_rate || 0))
const rateTone = computed(() => (rate.value >= 0.95 ? 'ok' : rate.value >= 0.8 ? 'warn' : 'bad'))
const late = computed(() => Number(kpis.value.orders_late || 0))
</script>

<template>
  <div v-if="!version" class="none">还没有排产版本，先排一次产。</div>
  <template v-else>
    <div class="hero">
      <RingProgress :value="rate" :size="58" :stroke="6" :tone="rateTone" />
      <div class="hero-text">
        <div class="hero-line">
          <span class="ver">版本 #{{ version.id }}</span>
          <NTag :type="toneType(late ? 'warn' : 'ok')" size="small" round :bordered="false">{{ late ? `拖期 ${late} 单` : '全部按期' }}</NTag>
        </div>
        <div class="hero-sub">
          {{ strategyLabel(version.strategy) }} · {{ version.solver }} · {{ Number(version.solve_seconds || 0).toFixed(1) }}s
        </div>
        <div class="hero-sub">{{ fmt(version.created_at) }} 排产</div>
      </div>
    </div>

    <div class="stats">
      <div class="stat">
        <span class="stat-v wb-num">{{ kpis.orders_total ?? 0 }}</span>
        <span class="stat-l">订单</span>
      </div>
      <div class="stat">
        <span class="stat-v wb-num" :class="{ 't-bad': late }">{{ late }}</span>
        <span class="stat-l">拖期</span>
      </div>
      <div class="stat">
        <span class="stat-v wb-num">{{ Number(kpis.makespan_hours || 0).toFixed(0) }}<small>h</small></span>
        <span class="stat-l">完工跨度</span>
      </div>
      <div class="stat">
        <span class="stat-v wb-num">{{ pct(progress.progress_rate) }}</span>
        <span class="stat-l">进度</span>
      </div>
    </div>

    <div v-if="kpis.bottleneck?.code" class="line">
      <span class="line-l">瓶颈设备</span>
      <span class="line-v"><code>{{ kpis.bottleneck.code }}</code> {{ pct(kpis.bottleneck.utilization) }}</span>
    </div>
    <div class="line">
      <span class="line-l">工序完成</span>
      <span class="line-v wb-num">{{ progress.tasks_done ?? 0 }} / {{ progress.tasks_total ?? 0 }}</span>
    </div>
  </template>
</template>

<style scoped>
.none { font-size: 11.5px; color: var(--text-4); padding: 6px 0; }
.hero { display: flex; align-items: center; gap: 12px; }
.hero-text { min-width: 0; display: flex; flex-direction: column; gap: 3px; }
.hero-line { display: flex; align-items: center; gap: 7px; }
.ver { font-size: 13px; font-weight: 650; color: var(--text-bright); }
.hero-sub { font-size: 10.5px; color: var(--text-4); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; }
.stat {
  display: flex; flex-direction: column; gap: 1px; padding: 7px 8px; border-radius: 9px;
  background: var(--bg-soft); border: 1px solid var(--line-soft);
}
.stat-v { font-size: 16px; font-weight: 700; color: var(--text-bright); line-height: 1.25; }
.stat-v small { font-size: 10px; font-weight: 500; color: var(--text-4); margin-left: 1px; }
.stat-l { font-size: 10px; color: var(--text-4); white-space: nowrap; }
.t-bad { color: var(--bad); }
.line { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 11.5px; }
.line-l { color: var(--text-4); }
.line-v { color: var(--text-2); }
.line-v code { font-family: var(--mono); font-size: 11px; color: var(--code); }
</style>
