<script setup lang="ts">
import type { Advice } from '../types'
import { pct } from '../utils'

defineProps<{ advice: Advice | null; llmEnabled: boolean }>()
const emit = defineEmits<{ (e: 'adopt'): void }>()
</script>

<template>
  <div class="strategy">
    <div class="panel-head">
      <h3>排产策略建议</h3>
      <span v-if="advice" class="tag">置信度 {{ pct(advice.confidence) }}</span>
    </div>

    <p v-if="!advice" class="rationale">正在分析订单结构与产能负荷…</p>

    <template v-else>
      <div class="line">
        <strong>{{ advice.label }}</strong>
        <span class="key">{{ advice.strategy }}</span>
        <span v-if="llmEnabled" class="llm">规则 + 大模型</span>
        <span v-else class="llm off">规则引擎</span>
      </div>
      <p class="rationale">{{ advice.rationale }}</p>

      <div class="factors">
        <div v-for="f in advice.factors" :key="f.name" class="factor">
          <span>{{ f.name }}：<b>{{ f.value }}</b></span>
          <span class="reading">{{ f.reading }}</span>
        </div>
      </div>

      <button class="btn primary adopt" @click="emit('adopt')">按该策略重新排产</button>

      <div v-if="advice.current" class="current">
        <span>当前版本策略：<b>{{ advice.current.strategy || '未排产' }}</b></span>
        <span v-if="advice.current.kpis?.orders_late != null">拖期 {{ advice.current.kpis.orders_late }} 单</span>
      </div>
    </template>
  </div>
</template>

<style scoped>
.strategy { display: flex; flex-direction: column; }
.panel-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.panel-head h3 { margin: 0; font-size: 14px; font-weight: 600; color: var(--text-bright); }
.tag { font-size: 10px; font-weight: 500; color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring); border-radius: 999px; padding: 2px 8px; }
.line { display: flex; align-items: center; gap: 10px; margin: 12px 0 6px; }
.line strong { font-size: 17px; color: var(--text-bright); }
.line .key { color: var(--text-3); font-size: 11px; }
.llm { margin-left: auto; font-size: 10px; padding: 2px 7px; border-radius: 6px; color: var(--info-soft); background: color-mix(in srgb, var(--info) 10%, transparent); border: 1px solid color-mix(in srgb, var(--info) 30%, transparent); }
.llm.off { color: var(--text-4); background: var(--deep); border-color: var(--line-soft); }
.rationale { margin: 0 0 10px; color: var(--text-2); line-height: 1.65; font-size: 12px; }
.factors { border-top: 1px solid var(--line-soft); }
.factor { display: flex; justify-content: space-between; gap: 10px; padding: 7px 0; border-bottom: 1px solid var(--line-soft); font-size: 11px; color: var(--text-3); }
.factor b { color: var(--text-bright); }
.factor .reading { color: var(--text-4); text-align: right; }
.adopt { margin-top: 12px; width: 100%; justify-content: center; }
.current { display: flex; justify-content: space-between; margin-top: 10px; font-size: 11px; color: var(--text-3); }
.current b { color: var(--code); }
</style>
