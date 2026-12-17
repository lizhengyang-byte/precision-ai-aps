<script setup lang="ts">
import type { ArtifactCard } from '../useAgentArtifacts'

// 卡片外壳：标题、实时标记、刷新、关闭；内容由各卡片自行渲染
defineProps<{ card: ArtifactCard }>()
const emit = defineEmits<{ (e: 'refresh'): void; (e: 'dismiss'): void }>()
</script>

<template>
  <article class="ac" :class="{ busy: card.loading }">
    <header class="ac-head">
      <span class="ac-ico"><SvgIcon :icon="card.icon" class="text-13px" /></span>
      <span class="ac-title">{{ card.title }}</span>
      <NTooltip v-if="card.updatedAt" placement="bottom">
        <template #trigger>
          <span class="ac-live">
            <i></i>实时 · {{ card.updatedAt }}
          </span>
        </template>
        卡片显示的是当前实时数据，不是当时快照
      </NTooltip>
      <NTooltip placement="bottom">
        <template #trigger>
          <button class="ac-btn" aria-label="刷新" :disabled="card.loading" @click="emit('refresh')">
            <SvgIcon icon="refresh" class="text-12px" :class="{ spin: card.loading }" />
          </button>
        </template>
        刷新
      </NTooltip>
      <NTooltip placement="bottom">
        <template #trigger>
          <button class="ac-btn" aria-label="移除卡片" @click="emit('dismiss')">
            <SvgIcon icon="close" class="text-12px" />
          </button>
        </template>
        移除卡片
      </NTooltip>
    </header>

    <div v-if="card.error" class="ac-error">
      <SvgIcon icon="alert" class="text-12px" />{{ card.error }}
    </div>
    <div v-else-if="!card.data && card.loading" class="ac-skeleton">
      <div class="skeleton" style="height: 46px"></div>
      <div class="skeleton" style="height: 14px; width: 72%"></div>
      <div class="skeleton" style="height: 14px; width: 54%"></div>
    </div>
    <div v-else class="ac-body">
      <slot />
    </div>
  </article>
</template>

<style scoped>
.ac {
  position: relative; display: flex; flex-direction: column; gap: 9px; padding: 11px 12px 12px;
  border-radius: 12px; background: var(--panel); border: 1px solid var(--line); box-shadow: var(--shadow-xs);
  transition: border-color 0.16s ease, box-shadow 0.2s var(--ease-out);
}
.ac:hover { border-color: var(--line-strong); }
.ac-head { display: flex; align-items: center; gap: 7px; min-width: 0; }
.ac-ico {
  width: 22px; height: 22px; flex: none; border-radius: 7px; display: grid; place-items: center;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.ac-title { flex: 1; min-width: 0; font-size: 12px; font-weight: 600; color: var(--text-bright); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ac-live {
  flex: none; display: inline-flex; align-items: center; gap: 4px; font-size: 10px; color: var(--text-4);
  font-variant-numeric: tabular-nums;
}
.ac-live i { width: 5px; height: 5px; border-radius: 50%; background: var(--ok); }
.hidden { display: none; }
.ac-btn {
  width: 22px; height: 22px; flex: none; border-radius: 6px; border: none; background: transparent;
  color: var(--text-4); cursor: pointer; display: grid; place-items: center;
  transition: color 0.14s ease, background 0.14s ease;
}
.ac-btn:hover:not(:disabled) { color: var(--accent); background: var(--accent-wash); }
.ac-btn:disabled { cursor: default; }
.spin { animation: rotate 0.7s linear infinite; }
.ac-body { display: flex; flex-direction: column; gap: 9px; min-width: 0; }
.ac-error {
  display: flex; align-items: center; gap: 6px; font-size: 11.5px; color: var(--bad);
  padding: 7px 9px; border-radius: 9px; background: color-mix(in srgb, var(--bad) 9%, transparent);
}
.ac-skeleton { display: flex; flex-direction: column; gap: 7px; }
</style>
