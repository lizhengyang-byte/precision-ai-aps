<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppIcon from '../common/AppIcon.vue'

const route = useRoute()

const items = computed(() => {
  const title = (route.meta.title as string) || '排产看板'
  const isHome = route.name === 'dashboard'
  return [{ label: '工作台', home: true }, ...(isHome ? [] : [{ label: title }])]
})
</script>

<template>
  <nav class="crumb">
    <template v-for="(c, i) in items" :key="i">
      <span class="crumb-item" :class="{ current: i === items.length - 1 }">
        <AppIcon v-if="c.home" name="home" :size="14" />
        <span>{{ c.label }}</span>
      </span>
      <span v-if="i < items.length - 1" class="sep"><AppIcon name="chevronRight" :size="13" /></span>
    </template>
  </nav>
</template>

<style scoped>
.crumb { display: flex; align-items: center; gap: 6px; }
.crumb-item {
  display: inline-flex; align-items: center; gap: 5px; font-size: 12.5px; color: var(--text-3);
}
.crumb-item.current { color: var(--text-bright); font-weight: 600; }
.sep { color: var(--text-4); display: inline-flex; }
</style>
