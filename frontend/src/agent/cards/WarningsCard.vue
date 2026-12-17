<script setup lang="ts">
import { computed } from 'vue'
import type { WarningItem, Warnings } from '../../types'
import { fmt } from '../../utils'
import { toneType } from '@/utils/tone'

const props = defineProps<{ data: Warnings }>()

const LEVELS = [
  { key: 'red', label: '红', tone: 'bad' as const, hint: '交期前 3 天或已逾期' },
  { key: 'yellow', label: '黄', tone: 'warn' as const, hint: '交期前 7 天' },
  { key: 'orange', label: '橙', tone: 'orange' as const, hint: '齐套未就绪' },
]

const list = computed(() =>
  LEVELS.flatMap((l) => (props.data?.[l.key as keyof Warnings] as WarningItem[] | undefined || []).map((it) => ({ ...it, tone: l.tone, level: l.label }))),
)
</script>

<template>
  <div class="levels">
    <NTooltip v-for="l in LEVELS" :key="l.key" placement="bottom">
      <template #trigger>
        <div class="level" :class="{ zero: !data?.summary?.[l.key as 'red' | 'yellow' | 'orange'] }">
          <NTag :type="toneType(data?.summary?.[l.key as 'red' | 'yellow' | 'orange'] ? l.tone : 'mute')" size="small" round :bordered="false">{{ l.label }}</NTag>
          <span class="level-n wb-num">{{ data?.summary?.[l.key as 'red' | 'yellow' | 'orange'] ?? 0 }}</span>
        </div>
      </template>
      {{ l.hint }}
    </NTooltip>
  </div>

  <div v-if="!list.length" class="ok"><SvgIcon icon="checkCircle" class="text-14px" />所有在制订单交期充裕</div>

  <div v-else class="rows">
    <div v-for="(w, i) in list.slice(0, 8)" :key="w.production_no + w.level + i" class="row">
      <NTag :type="toneType(w.tone)" size="small" round :bordered="false">{{ w.level }}</NTag>
      <div class="row-text">
        <div class="row-top">
          <code>{{ w.production_no }}</code>
          <span class="row-prod">{{ w.product }} × {{ w.qty }}</span>
        </div>
        <div class="row-sub">{{ w.reason }} · 交期 {{ fmt(w.due) }}</div>
      </div>
    </div>
    <div v-if="list.length > 8" class="more">还有 {{ list.length - 8 }} 条，在对话里让它展开</div>
  </div>
</template>

<style scoped>
.levels { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }
.level {
  display: flex; align-items: center; justify-content: space-between; gap: 6px;
  padding: 6px 9px; border-radius: 9px; background: var(--bg-soft); border: 1px solid var(--line-soft);
}
.level.zero { opacity: 0.6; }
.level-n { font-size: 16px; font-weight: 700; color: var(--text-bright); }
.ok { display: flex; align-items: center; gap: 7px; font-size: 11.5px; color: var(--ok); padding: 4px 0; }
.rows { display: flex; flex-direction: column; gap: 5px; }
.row { display: flex; align-items: flex-start; gap: 8px; padding: 6px 8px; border-radius: 9px; background: var(--bg-soft); border: 1px solid var(--line-soft); }
.row-text { min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.row-top { display: flex; align-items: center; gap: 7px; min-width: 0; }
.row-top code { font-family: var(--mono); font-size: 11px; font-weight: 600; color: var(--code); flex: none; }
.row-prod { font-size: 11.5px; color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.row-sub { font-size: 10.5px; color: var(--text-4); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.more { font-size: 10.5px; color: var(--text-4); text-align: center; padding-top: 2px; }
</style>
