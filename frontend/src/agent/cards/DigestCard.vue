<script setup lang="ts">
import type { Digest } from '../../types'
import { fmt } from '../../utils'
import { toneType } from '@/utils/tone'

defineProps<{ digest: Digest }>()
const emit = defineEmits<{ (e: 'followup', text: string): void }>()

const TONES = ['ok', 'warn', 'bad', 'info', 'mute', 'orange'] as const
const tone = (t?: string) => (TONES.includes(t as any) ? (t as (typeof TONES)[number]) : 'mute')
</script>

<template>
  <div class="dg">
    <div class="dg-head" :class="`t-${tone(digest.tone)}`">
      <NTag :type="toneType(tone(digest.tone))" size="small" round :bordered="false">{{ digest.title || digest.kind }}</NTag>
      <span class="dg-time wb-num">{{ fmt(digest.generated_at) }}</span>
    </div>

    <div class="dg-headline">{{ digest.headline }}</div>

    <div v-if="digest.metrics?.length" class="dg-metrics">
      <div v-for="m in digest.metrics" :key="m.label" class="dg-metric">
        <span class="dg-metric-v wb-num" :class="`t-${tone(m.tone)}`">{{ m.value }}</span>
        <span class="dg-metric-l">{{ m.label }}</span>
      </div>
    </div>

    <div v-if="digest.table?.rows?.length" class="dg-table">
      <table>
        <thead>
          <tr><th v-for="c in digest.table.columns" :key="c">{{ c }}</th></tr>
        </thead>
        <tbody>
          <tr v-for="(row, i) in digest.table.rows" :key="i">
            <td v-for="(cell, j) in row" :key="j" :class="{ code: j === 1 }">{{ cell }}</td>
          </tr>
        </tbody>
      </table>
      <div v-if="digest.table.truncated" class="dg-trunc">另有 {{ digest.table.truncated }} 行未列出</div>
    </div>

    <ul v-if="digest.items?.length" class="dg-items">
      <li v-for="it in digest.items" :key="it">{{ it }}</li>
    </ul>

    <button v-if="digest.followup" class="dg-follow" @click="emit('followup', digest.followup)">
      <SvgIcon icon="sparkles" class="text-12px" />
      <span>在对话中追问</span>
      <SvgIcon icon="arrowRight" class="text-11px" />
    </button>
  </div>
</template>

<style scoped>
.dg { display: flex; flex-direction: column; gap: 8px; }
.dg-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.dg-time { font-size: 10.5px; color: var(--text-4); }
.dg-headline { font-size: 12.5px; font-weight: 600; line-height: 1.6; color: var(--text-bright); }
.dg-headline::before { content: ""; display: inline-block; width: 3px; height: 0.9em; margin-right: 7px; border-radius: 2px; background: currentColor; vertical-align: -0.08em; }
.dg-head.t-ok ~ .dg-headline { color: var(--ok); }
.dg-head.t-warn ~ .dg-headline { color: var(--warn-soft); }
.dg-head.t-bad ~ .dg-headline { color: var(--bad); }
.dg-metrics { display: flex; flex-wrap: wrap; gap: 6px; }
.dg-metric {
  flex: 1 1 72px; display: flex; flex-direction: column; gap: 1px; padding: 6px 9px; border-radius: 9px;
  background: var(--bg-soft); border: 1px solid var(--line-soft);
}
.dg-metric-v { font-size: 15px; font-weight: 700; color: var(--text-bright); line-height: 1.3; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.dg-metric-l { font-size: 10px; color: var(--text-4); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.t-ok { color: var(--ok); } .t-warn { color: var(--warn); } .t-bad { color: var(--bad); } .t-info { color: var(--info); } .t-mute { color: var(--text-3); }
.dg-table { overflow-x: auto; border-radius: 9px; border: 1px solid var(--line-soft); background: var(--bg-soft); }
.dg-table table { width: 100%; border-collapse: collapse; font-size: 10.5px; }
.dg-table th, .dg-table td { padding: 5px 8px; text-align: left; white-space: nowrap; border-bottom: 1px solid var(--line-soft); }
.dg-table th { color: var(--text-4); font-weight: 600; background: color-mix(in srgb, var(--accent) 5%, transparent); position: sticky; top: 0; }
.dg-table tr:last-child td { border-bottom: none; }
.dg-table td { color: var(--text-2); max-width: 240px; overflow: hidden; text-overflow: ellipsis; }
.dg-table td.code { font-family: var(--mono); color: var(--code); }
.dg-trunc { font-size: 10px; color: var(--text-4); padding: 4px 8px; }
.dg-items { margin: 0; padding-left: 16px; font-size: 11px; line-height: 1.65; color: var(--text-3); }
.dg-follow {
  align-self: flex-start; display: inline-flex; align-items: center; gap: 5px; height: 26px; padding: 0 10px;
  border-radius: 8px; border: 1px solid var(--accent-ring); background: var(--accent-wash); color: var(--accent);
  font: inherit; font-size: 11.5px; font-weight: 500; cursor: pointer;
  transition: background 0.14s ease, border-color 0.14s ease, transform 0.12s var(--ease-out);
}
.dg-follow:hover { border-color: var(--accent); transform: translateX(1px); }
</style>
