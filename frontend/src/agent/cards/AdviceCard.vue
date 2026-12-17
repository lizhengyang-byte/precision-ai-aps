<script setup lang="ts">
import { computed } from 'vue'
import type { Advice } from '../../types'
import { pct } from '../../utils'
import { toneType } from '@/utils/tone'

const props = defineProps<{ data: Advice }>()

const factors = computed(() => (props.data?.factors || []).slice(0, 5))
const alternatives = computed(() => (props.data?.alternatives || []).slice(0, 3))
const confidence = computed(() => Number(props.data?.confidence || 0))
const confTone = computed(() => (confidence.value >= 0.75 ? 'ok' : confidence.value >= 0.5 ? 'warn' : 'mute'))
</script>

<template>
  <div class="hero">
    <span class="hero-ico"><SvgIcon icon="sparkles" class="text-16px" /></span>
    <div class="hero-text">
      <div class="hero-line">
        <strong>{{ data?.label || data?.strategy || '策略推荐' }}</strong>
        <NTag :type="toneType(confTone)" size="small" round :bordered="false">把握 {{ pct(confidence) }}</NTag>
      </div>
      <span>{{ data?.description }}</span>
    </div>
  </div>

  <div v-if="data?.rationale" class="why">{{ data.rationale }}</div>

  <div v-if="factors.length" class="block">
    <div class="block-title"><SvgIcon icon="activity" class="text-12px" />依据</div>
    <NTooltip v-for="f in factors" :key="f.name" placement="bottom">
      <template #trigger>
        <div class="factor">
          <span class="factor-name">{{ f.name }}</span>
          <span class="factor-val">{{ f.value }}</span>
          <span class="factor-bar"><i :style="{ width: pct(Math.min(Math.max(f.score, 0), 1)) }"></i></span>
        </div>
      </template>
      {{ f.reading }}
    </NTooltip>
  </div>

  <div v-if="alternatives.length" class="block">
    <div class="block-title"><SvgIcon icon="layers" class="text-12px" />备选</div>
    <div v-for="a in alternatives" :key="a.strategy" class="alt">
      <strong>{{ a.label }}</strong>
      <span>{{ a.when }}</span>
    </div>
  </div>

  <div v-if="data?.llm_enabled === false" class="note">未配置大模型，以上为确定性规则给出的建议。</div>
</template>

<style scoped>
.hero { display: flex; align-items: flex-start; gap: 10px; }
.hero-ico {
  flex: none; width: 30px; height: 30px; border-radius: 9px; display: grid; place-items: center;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.hero-text { min-width: 0; display: flex; flex-direction: column; gap: 3px; }
.hero-line { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
.hero-line strong { font-size: 13px; font-weight: 650; color: var(--text-bright); }
.hero-text span { font-size: 11px; line-height: 1.55; color: var(--text-3); }
.why {
  font-size: 11.5px; line-height: 1.65; color: var(--text-2); padding: 7px 9px; border-radius: 9px;
  background: var(--bg-soft); border: 1px solid var(--line-soft); border-left: 2px solid var(--accent-ring);
}
.block { display: flex; flex-direction: column; gap: 5px; }
.block-title { display: flex; align-items: center; gap: 5px; font-size: 10.5px; color: var(--text-4); }
.factor { display: grid; grid-template-columns: 64px 1fr 56px; align-items: center; gap: 8px; font-size: 11px; }
.factor-name { color: var(--text-4); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.factor-val { color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.factor-bar { height: 5px; border-radius: 4px; background: var(--bg-soft); overflow: hidden; }
.factor-bar i { display: block; height: 100%; border-radius: 4px; background: var(--accent); animation: grow-x 0.8s var(--ease-out) both; transform-origin: left; }
.alt { display: flex; align-items: baseline; gap: 7px; font-size: 11px; line-height: 1.55; }
.alt strong { flex: none; font-weight: 600; color: var(--text-2); }
.alt span { color: var(--text-4); }
.note { font-size: 10px; color: var(--text-4); }
@keyframes grow-x { from { transform: scaleX(0); } to { transform: scaleX(1); } }
</style>
