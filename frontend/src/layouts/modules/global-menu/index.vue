<script setup lang="ts">
import { computed } from 'vue';
import type { Component } from 'vue';
import { useAppStore } from '@/store/modules/app';
import { useThemeStore } from '@/store/modules/theme';
import HorizontalMenu from './modules/horizontal-menu.vue';
import VerticalMenu from './modules/vertical-menu.vue';

defineOptions({
  name: 'GlobalMenu',
});

const appStore = useAppStore();
const themeStore = useThemeStore();

const activeMenu = computed<Component>(() => (themeStore.layout.mode === 'horizontal' ? HorizontalMenu : VerticalMenu));

const reRenderVertical = computed(() => themeStore.layout.mode === 'vertical' && appStore.isMobile);
</script>

<template>
  <component :is="activeMenu" :key="reRenderVertical" />
</template>

<style scoped></style>
