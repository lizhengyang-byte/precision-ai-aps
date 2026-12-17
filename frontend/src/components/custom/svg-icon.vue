<script setup lang="ts">
import { computed, useAttrs } from 'vue';
import type { Component } from 'vue';
import { icons } from './icons';

defineOptions({ name: 'SvgIcon', inheritAttrs: false });

/**
 * Props
 *
 * - 支持 iconify 图标名（查静态映射表）与本地 svg（localIcon）
 * - icon 与 localIcon 同时传入时优先渲染 localIcon
 */
interface Props {
  /** Iconify icon name */
  icon?: string;
  /** Local svg icon name */
  localIcon?: string;
}

const props = defineProps<Props>();

const attrs = useAttrs();

const bindAttrs = computed(() => ({
  class: (attrs.class as string) || '',
  style: (attrs.style as string | Record<string, string>) || undefined,
}));

const localIcons = import.meta.glob('../../assets/svg-icon/*.svg', {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>;

const localIconSvg = computed(() => {
  if (!props.localIcon) return '';
  const raw = localIcons[`../../assets/svg-icon/${props.localIcon}.svg`];
  if (!raw) {
    if (import.meta.env.DEV) {
      console.warn(`[SvgIcon] 未知本地图标：${props.localIcon}`);
    }
    return '';
  }
  // 本地 svg 无宽高（仅 viewBox），注入 1em 让它随 font-size 缩放
  return raw.replace('<svg', '<svg width="1em" height="1em"');
});

const iconComponent = computed<Component | null>(() => {
  if (props.localIcon || !props.icon) return null;

  const component = icons[props.icon];
  if (!component && import.meta.env.DEV) {
    console.warn(`[SvgIcon] 未知图标名：${props.icon}`);
  }
  return component || null;
});
</script>

<template>
  <span v-if="localIcon" class="inline-block" :class="bindAttrs.class" :style="bindAttrs.style">
    <span class="inline-flex" v-html="localIconSvg"></span>
  </span>
  <component :is="iconComponent" v-else-if="iconComponent" :class="bindAttrs.class" :style="bindAttrs.style" />
</template>
