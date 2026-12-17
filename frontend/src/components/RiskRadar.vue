<script setup lang="ts">
import { computed } from 'vue'
import type { Radar } from '../types'
import { pct, num } from '../utils'
import { toneType } from '@/utils/tone'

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
      <h3><SvgIcon icon="activity" class="text-15px" />交付风险雷达</h3>
      <span v-if="risks.length" class="count">{{ risks.length }}</span>
    </div>

    <div v-if="!radar" class="skeleton-wrap">
      <div class="skeleton" style="height: 34px"></div>
      <div class="skeleton" style="height: 34px"></div>
      <div class="skeleton" style="height: 34px; width: 80%"></div>
    </div>

    <template v-else>
      <div class="risk-list">
        <div v-if="!risks.length" class="risk-none"><SvgIcon icon="checkCircle" class="text-15px" />暂无订单风险</div>
        <div v-for="(r, i) in risks" :key="r.order_id + r.order_code" class="risk reveal" :style="{ '--i': i }">
          <NTag v-if="r.warn_level && r.warn_level !== '—'" :type="toneType(warnTone(r.warn_level))" size="small" round :bordered="false">{{ r.warn_level }}</NTag>
          <NTag v-else :type="toneType(tone(r.level))" size="small" round :bordered="false">{{ r.level }}</NTag>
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
        <div class="block-title"><SvgIcon icon="gauge" class="text-13px" />瓶颈设备</div>
        <div v-for="b in bottlenecks" :key="b.code" class="meter">
          <div class="meter-head">
            <span class="code">{{ b.code }}</span>
            <span :class="b.level === '高' ? 't-bad' : b.level === '中' ? 't-warn' : 't-ok'">{{ pct(b.utilization) }}</span>
          </div>
          <div class="meter-bar">
            <i :style="{ width: pct(b.utilization) }" :class="b.level === '高' ? 'hi' : b.level === '中' ? 'mid' : 'lo'"></i>
          </div>
          <div class="meter-sub">预计排队 {{ num(b.queue_hours, 1) }} h</div>
        </div>
      </div>

      <div v-if="gaps.length" class="block">
        <div class="block-title"><SvgIcon icon="users" class="text-13px" />单点技能依赖</div>
        <div v-for="g in gaps.slice(0, 3)" :key="g.process_type + g.order_code" class="gap-line">
          <span class="chip">{{ g.process_type }}</span>
          <span>{{ g.note }}</span>
        </div>
      </div>

      <div v-if="suggestions.length" class="block">
        <div class="block-title"><SvgIcon icon="sparkles" class="text-13px" />建议</div>
        <div v-for="s in suggestions" :key="s" class="sugg">
          <SvgIcon icon="chevronRight" class="text-12px" /><span>{{ s }}</span>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.radar { display: flex; flex-direction: column; }
.panel-head { display: flex; align-items: center; gap: 8px; }
.panel-head h3 { margin: 0; font-size: 14px; font-weight: 600; color: var(--text-bright); display: inline-flex; align-items: center; gap: 7px; }
.panel-head h3 :deep(svg) { color: var(--accent); }
.count {
  font-size: 10px; font-weight: 600; color: var(--accent);
  background: var(--accent-wash); border: 1px solid var(--accent-ring);
  border-radius: 999px; padding: 1px 7px; font-variant-numeric: tabular-nums;
}
.skeleton-wrap { display: flex; flex-direction: column; gap: 8px; margin-top: 12px; }
.risk-list { display: flex; flex-direction: column; gap: 6px; margin-top: 12px; }
.risk-none { display: flex; align-items: center; gap: 7px; color: var(--text-3); font-size: 12px; padding: 8px 0; }
.risk-none :deep(svg) { color: var(--ok); }
.risk {
  display: flex; gap: 8px; align-items: center; font-size: 12px; padding: 7px 10px;
  background: var(--deep); border: 1px solid var(--line-soft); border-radius: 9px;
  transition: border-color 0.16s ease, background 0.16s ease, transform 0.22s var(--ease-out);
}
.risk:hover { border-color: var(--line-strong); background: var(--card-2); transform: translateX(3px); }
.risk .code { color: var(--code); font-weight: 600; flex: none; }
.risk .reason { color: var(--text-3); min-width: 0; }
.risk .reason .dual { font-style: normal; color: var(--text-4); margin-left: 6px; font-size: 10px; }
.block { margin-top: 14px; }
.block-title {
  display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--text-4);
  margin-bottom: 9px; letter-spacing: 0.3px;
}
.meter { margin-bottom: 11px; }
.meter-head { display: flex; justify-content: space-between; font-size: 11px; margin-bottom: 5px; }
.meter-head .code { color: var(--code); font-weight: 600; }
.t-bad { color: var(--bad); } .t-warn { color: var(--warn); } .t-ok { color: var(--ok); }
.meter-bar { height: 6px; border-radius: 4px; background: var(--deep); overflow: hidden; }
.meter-bar i {
  display: block; height: 100%; border-radius: 4px;
  animation: grow-x 0.8s cubic-bezier(0.16, 1, 0.3, 1) both; transform-origin: left;
}
.meter-bar i.hi { background: linear-gradient(90deg, var(--bad), var(--warn)); }
.meter-bar i.mid { background: linear-gradient(90deg, var(--warn), var(--info)); }
.meter-bar i.lo { background: linear-gradient(90deg, var(--accent), var(--info)); }
.meter-sub { font-size: 10px; color: var(--text-4); margin-top: 4px; }
.gap-line { display: flex; gap: 8px; align-items: center; font-size: 11px; color: var(--text-3); margin-bottom: 6px; }
.chip {
  font-size: 10px; padding: 2px 7px; border-radius: 6px; flex: none;
  color: var(--code); background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.sugg {
  display: flex; align-items: flex-start; gap: 5px; font-size: 11px; color: var(--text-3);
  line-height: 1.7; margin-bottom: 3px;
}
.sugg :deep(svg) { color: var(--accent); flex: none; margin-top: 4px; }
@keyframes grow-x { from { transform: scaleX(0); } to { transform: scaleX(1); } }
</style>
