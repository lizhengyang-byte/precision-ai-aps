<script setup lang="ts">
import { computed } from 'vue'
import type { Radar } from '../types'
import { pct, num } from '../utils'
import Pill from './Pill.vue'

const props = defineProps<{ radar: Radar | null }>()

const tone = (level: string) => (level === '高' ? 'bad' : level === '中' ? 'warn' : 'ok') as const
const warnTone = (w?: string) => (w === '红' ? 'bad' : w === '黄' ? 'warn' : w === '橙' ? 'orange' : 'ok') as const

const risks = computed(() => (props.radar?.risks || []).slice(0, 5))
const bottlenecks = computed(() => (props.radar?.bottleneck || []).slice(0, 3))
const gaps = computed(() => props.radar?.skill_gaps || [])
const suggestions = computed(() => (props.radar?.suggestions || []).slice(0, 3))
</script>

<template>
  <div class="radar">
    <div class="panel-head">
      <h3>交付风险雷达</h3>
      <span v-if="risks.length" class="count">{{ risks.length }}</span>
    </div>

    <div v-if="!radar" class="placeholder">正在分析…</div>

    <template v-else>
      <div class="risk-list">
        <div v-if="!risks.length" class="risk-none">暂无订单风险</div>
        <div v-for="r in risks" :key="r.order_id + r.order_code" class="risk">
          <Pill v-if="r.warn_level && r.warn_level !== '—'" :tone="warnTone(r.warn_level)">{{ r.warn_level }}</Pill>
          <Pill v-else :tone="tone(r.level)">{{ r.level }}</Pill>
          <span class="code">{{ r.order_code }}</span>
          <span class="reason">
            {{ r.reason }}
            <em v-if="r.planned_due && r.slack_planned_days !== undefined" class="dual">
              内部承诺 {{ r.slack_planned_days }} 天
            </em>
          </span>
        </div>
      </div>

      <div v-if="bottlenecks.length" class="block">
        <div class="block-title">瓶颈设备</div>
        <div v-for="b in bottlenecks" :key="b.code" class="meter">
          <div class="meter-head">
            <span>{{ b.code }}</span>
            <span :class="b.level === '高' ? 't-bad' : b.level === '中' ? 't-warn' : 't-ok'">{{ pct(b.utilization) }}</span>
          </div>
          <div class="meter-bar"><i :style="{ width: pct(b.utilization) }" :class="b.level === '高' ? 'hi' : b.level === '中' ? 'mid' : 'lo'"></i></div>
          <div class="meter-sub">预计排队 {{ num(b.queue_hours, 1) }} h</div>
        </div>
      </div>

      <div v-if="gaps.length" class="block">
        <div class="block-title">单点技能依赖</div>
        <div v-for="g in gaps.slice(0, 3)" :key="g.process_type + g.order_code" class="gap-line">
          <span class="chip">{{ g.process_type }}</span>
          <span>{{ g.note }}</span>
        </div>
      </div>

      <div v-if="suggestions.length" class="block">
        <div class="block-title">建议</div>
        <div v-for="s in suggestions" :key="s" class="sugg">· {{ s }}</div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.radar { display: flex; flex-direction: column; }
.panel-head { display: flex; align-items: center; gap: 8px; }
.panel-head h3 { margin: 0; font-size: 14px; font-weight: 600; color: var(--text-bright); }
.count {
  font-size: 10px; font-weight: 600; color: var(--accent);
  background: var(--accent-wash); border: 1px solid var(--accent-ring);
  border-radius: 999px; padding: 1px 7px;
}
.placeholder { color: var(--text-3); font-size: 12px; padding: 8px 0; }
.risk-list { display: flex; flex-direction: column; gap: 6px; margin-top: 10px; }
.risk-none { color: var(--text-3); font-size: 12px; padding: 6px 0; }
.risk {
  display: flex; gap: 8px; align-items: center; font-size: 12px; padding: 7px 10px;
  background: var(--deep); border: 1px solid var(--line-soft); border-radius: 9px;
}
.risk .code { color: var(--code); font-weight: 600; flex: none; }
.risk .reason { color: var(--text-3); }
.risk .reason .dual { font-style: normal; color: var(--text-4); margin-left: 6px; font-size: 10px; }
.block { margin-top: 14px; }
.block-title { font-size: 11px; color: var(--text-4); margin-bottom: 8px; letter-spacing: 0.3px; }
.meter { margin-bottom: 10px; }
.meter-head { display: flex; justify-content: space-between; font-size: 11px; margin-bottom: 4px; }
.meter-head span:first-child { color: var(--code); font-weight: 600; }
.t-bad { color: var(--bad); } .t-warn { color: var(--warn); } .t-ok { color: var(--ok); }
.meter-bar { height: 6px; border-radius: 4px; background: var(--deep); overflow: hidden; }
.meter-bar i { display: block; height: 100%; border-radius: 4px; }
.meter-bar i.hi { background: linear-gradient(90deg, #f26b6b, #f5b544); }
.meter-bar i.mid { background: linear-gradient(90deg, #f5b544, #22d3ee); }
.meter-bar i.lo { background: linear-gradient(90deg, #4f8cff, #22d3ee); }
.meter-sub { font-size: 10px; color: var(--text-4); margin-top: 3px; }
.gap-line { display: flex; gap: 8px; align-items: center; font-size: 11px; color: var(--text-3); margin-bottom: 5px; }
.chip {
  font-size: 10px; padding: 2px 7px; border-radius: 6px; flex: none;
  color: var(--code); background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.sugg { font-size: 11px; color: var(--text-3); line-height: 1.7; }
</style>
