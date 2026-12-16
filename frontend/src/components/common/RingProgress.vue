<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'

const props = withDefaults(
  defineProps<{
    /** 0~1 */
    value: number
    size?: number
    stroke?: number
    tone?: 'accent' | 'ok' | 'warn' | 'bad' | 'info'
    label?: string
  }>(),
  { size: 64, stroke: 6, tone: 'accent', label: '' },
)

const mounted = ref(false)
onMounted(() => requestAnimationFrame(() => (mounted.value = true)))

const r = computed(() => (props.size - props.stroke) / 2)
const c = computed(() => 2 * Math.PI * r.value)
const clamped = computed(() => Math.min(Math.max(props.value || 0, 0), 1))
const dash = computed(() => `${c.value * (mounted.value ? clamped.value : 0)} ${c.value}`)
const toneColor = computed(() => `var(--${props.tone === 'accent' ? 'accent' : props.tone})`)
</script>

<template>
  <div class="ring" :style="{ width: size + 'px', height: size + 'px' }">
    <svg :width="size" :height="size" :viewBox="`0 0 ${size} ${size}`">
      <circle
        class="ring-track"
        :cx="size / 2"
        :cy="size / 2"
        :r="r"
        fill="none"
        :stroke-width="stroke"
      />
      <circle
        class="ring-bar"
        :cx="size / 2"
        :cy="size / 2"
        :r="r"
        fill="none"
        :stroke="toneColor"
        :stroke-width="stroke"
        stroke-linecap="round"
        :stroke-dasharray="dash"
        :transform="`rotate(-90 ${size / 2} ${size / 2})`"
      />
    </svg>
    <div class="ring-label" :style="{ color: toneColor }">
      <slot>{{ label || Math.round(clamped * 100) + '%' }}</slot>
    </div>
  </div>
</template>

<style scoped>
.ring { position: relative; display: inline-grid; place-items: center; flex: none; }
.ring svg { display: block; }
.ring-track { stroke: var(--deep); }
.ring-bar { transition: stroke-dasharray 1s cubic-bezier(0.16, 1, 0.3, 1); filter: drop-shadow(0 0 6px color-mix(in srgb, currentColor 30%, transparent)); }
.ring-label {
  position: absolute; inset: 0; display: grid; place-items: center;
  font-size: 11px; font-weight: 700; font-variant-numeric: tabular-nums; letter-spacing: 0.2px;
}
</style>
