<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

const props = withDefaults(
  defineProps<{
    values: number[]
    width?: number
    height?: number
    tone?: 'accent' | 'ok' | 'warn' | 'bad' | 'info'
  }>(),
  { width: 96, height: 30, tone: 'accent' },
)

const id = `spark-${Math.random().toString(36).slice(2, 9)}`
const mounted = ref(false)
onMounted(() => requestAnimationFrame(() => (mounted.value = true)))

const color = computed(() => `var(--${props.tone})`)

const points = computed(() => {
  const vs = props.values.filter((v) => Number.isFinite(v))
  const pad = 3
  const w = props.width - pad * 2
  const h = props.height - pad * 2
  // 单点数据（只有一个版本）：退化为居中的一根短横线 + 端点
  if (vs.length < 2) {
    const y = pad + h / 2
    return {
      line: `${pad},${y} ${pad + w},${y}`,
      area: '',
      last: { x: pad + w, y },
      flat: true,
    }
  }
  const min = Math.min(...vs)
  const max = Math.max(...vs)
  const span = max - min || 1
  const pts = vs.map((v, i) => ({
    x: pad + (i / (vs.length - 1)) * w,
    y: pad + h - ((v - min) / span) * h,
  }))
  const line = pts.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ')
  const area = `${pts[0].x.toFixed(1)},${props.height} ${line} ${pts[pts.length - 1].x.toFixed(1)},${props.height}`
  return { line, area, last: pts[pts.length - 1], flat: false }
})
</script>

<template>
  <svg
    v-if="points.line"
    class="spark"
    :width="width"
    :height="height"
    :viewBox="`0 0 ${width} ${height}`"
    :style="{ opacity: mounted ? 1 : 0 }"
    aria-hidden="true"
  >
    <defs>
      <linearGradient :id="id" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" :stop-color="color" stop-opacity="0.32" />
        <stop offset="100%" :stop-color="color" stop-opacity="0" />
      </linearGradient>
    </defs>
    <polygon v-if="points.area" :points="points.area" :fill="`url(#${id})`" />
    <polyline
      :points="points.line"
      fill="none"
      :stroke="color"
      :stroke-width="points.flat ? 1.2 : 1.8"
      :stroke-dasharray="points.flat ? '3 3' : undefined"
      stroke-linecap="round"
      stroke-linejoin="round"
    />
    <circle v-if="points.last" :cx="points.last.x" :cy="points.last.y" r="2.6" :fill="color" />
  </svg>
</template>

<style scoped>
.spark { display: block; overflow: visible; transition: opacity 0.5s ease; }
</style>
