<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = withDefaults(
  defineProps<{ value: number; decimals?: number; duration?: number }>(),
  { decimals: 0, duration: 900 },
)

const shown = ref(props.value)
let raf = 0
const reduceMotion = () =>
  typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

function animate(to: number) {
  cancelAnimationFrame(raf)
  const from = shown.value
  if (from === to) return
  if (reduceMotion()) {
    shown.value = to
    return
  }
  const start = performance.now()
  const dur = Math.max(props.duration, 1)
  const step = (now: number) => {
    const t = Math.min((now - start) / dur, 1)
    const eased = 1 - Math.pow(1 - t, 3) // easeOutCubic
    shown.value = from + (to - from) * eased
    if (t < 1) raf = requestAnimationFrame(step)
    else shown.value = to
  }
  raf = requestAnimationFrame(step)
}

onMounted(() => {
  if (!reduceMotion()) {
    shown.value = 0
    animate(props.value)
  }
})
watch(() => props.value, animate)
onBeforeUnmount(() => cancelAnimationFrame(raf))
</script>

<template>
  <span class="count-up">{{ shown.toFixed(decimals) }}</span>
</template>

<style scoped>
.count-up { font-variant-numeric: tabular-nums; }
</style>
