<script setup lang="ts">
defineProps<{ tone?: 'ok' | 'warn' | 'bad' | 'info' | 'mute' | 'orange' }>()
</script>

<template>
  <span class="pill" :class="tone || 'mute'"><slot /></span>
</template>
