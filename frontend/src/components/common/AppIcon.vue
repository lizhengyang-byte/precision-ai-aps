<script setup lang="ts">
import { computed } from 'vue'
import { ICONS } from './icons'

const props = withDefaults(defineProps<{ name: string; size?: number | string; stroke?: number }>(), {
  size: 18,
  stroke: 1.8,
})

const raw = computed(() => ICONS[props.name] || ICONS.dot)
</script>

<template>
  <svg
    class="app-icon"
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    :stroke-width="stroke"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    v-html="raw"
  />
</template>

<style scoped>
.app-icon { flex: none; display: inline-block; vertical-align: -0.14em; pointer-events: none; }
</style>
