<script setup lang="ts">
import { computed, inject } from 'vue'
import { agentChatKey } from './keys'
import { WRITE_TOOLS } from './toolMeta'

const chat = inject(agentChatKey)!

interface Step {
  key: string
  name: string
  label: string
  state: 'running' | 'done'
  ok: boolean
  ms: number
  summary: string
  args: Record<string, any>
  at: string
}

interface Turn {
  no: number
  question: string
  at: string
  steps: Step[]
  ms: number
}

const turns = computed<Turn[]>(() => {
  const out: Turn[] = []
  let current: Turn | null = null
  chat.messages.forEach((m, i) => {
    if (m.role === 'user') {
      current = { no: out.length + 1, question: m.content, at: m.at, steps: [], ms: 0 }
      out.push(current)
      return
    }
    if (!current) {
      current = { no: out.length + 1, question: '', at: m.at, steps: [], ms: 0 }
      out.push(current)
    }
    ;(m.tools || []).forEach((t, j) => {
      current!.steps.push({
        key: `${i}-${j}`,
        name: t.name,
        label: t.label,
        state: t.state,
        ok: t.ok,
        ms: t.ms,
        summary: t.summary,
        args: t.args || {},
        at: m.at,
      })
      current!.ms += t.ms || 0
    })
  })
  return out.filter((t) => t.steps.length)
})

const total = computed(() => turns.value.reduce((n, t) => n + t.steps.length, 0))

/** 参数压成一行：strategy=due_date · time_limit=20 */
function argsLine(args: Record<string, any>): string {
  return Object.entries(args)
    .filter(([, v]) => v !== null && v !== undefined && v !== '')
    .slice(0, 4)
    .map(([k, v]) => `${k}=${typeof v === 'object' ? JSON.stringify(v) : v}`)
    .join(' · ')
}

function argsJson(args: Record<string, any>): string {
  try {
    return JSON.stringify(args, null, 2)
  } catch {
    return String(args)
  }
}
</script>

<template>
  <section class="trace">
    <header class="side-head">
      <div class="side-title">
        <SvgIcon icon="listTree" class="text-14px" />
        <span>执行轨迹</span>
        <em v-if="total" class="side-count wb-num">{{ total }}</em>
      </div>
      <span v-if="turns.length" class="side-sub wb-num">共 {{ turns.length }} 轮 · {{ (total ? turns.reduce((n, t) => n + t.ms, 0) / 1000 : 0).toFixed(1) }}s</span>
    </header>

    <div v-if="!turns.length" class="wb-empty">
      <span class="wb-empty-ico"><SvgIcon icon="listTree" class="text-17px" /></span>
      <span>对话里每调用一次工具，<br />这里都会记下它做了什么、查到什么。</span>
    </div>

    <div v-else class="turns">
      <div v-for="turn in turns" :key="turn.no" class="turn">
        <div class="turn-head">
          <span class="turn-no wb-num">第 {{ turn.no }} 轮</span>
          <NTooltip placement="bottom">
            <template #trigger>
              <span class="turn-q">{{ turn.question || '（无提问）' }}</span>
            </template>
            {{ turn.question }}
          </NTooltip>
          <span class="turn-ms wb-num">{{ (turn.ms / 1000).toFixed(1) }}s</span>
        </div>

        <ol class="steps">
          <li v-for="s in turn.steps" :key="s.key" class="step" :class="s.state === 'running' ? 'running' : s.ok ? 'done' : 'bad'">
            <span class="step-dot">
              <span v-if="s.state === 'running'" class="wb-spin" style="width: 8px; height: 8px; border-width: 1.5px"></span>
              <SvgIcon v-else :icon="s.ok ? 'check' : 'alert'" class="text-10px" />
            </span>
            <div class="step-body">
              <div class="step-line">
                <span class="step-name">{{ s.label }}</span>
                <em v-if="WRITE_TOOLS.has(s.name)" class="step-write">写</em>
                <span class="step-ms wb-num">{{ s.state === 'running' ? '进行中' : `${s.ms}ms` }}</span>
              </div>
              <div v-if="s.summary" class="step-sum">{{ s.summary }}</div>
              <div v-else-if="s.state === 'running'" class="step-sum dim">正在执行…</div>
              <div v-if="Object.keys(s.args).length" class="step-args">{{ argsLine(s.args) }}</div>
              <details v-if="Object.keys(s.args).length" class="step-raw">
                <summary>原始参数</summary>
                <pre>{{ argsJson(s.args) }}</pre>
              </details>
            </div>
          </li>
        </ol>
      </div>
    </div>
  </section>
</template>

<style scoped>
.trace { flex: 1 1 46%; min-height: 150px; display: flex; flex-direction: column; overflow: hidden; }

.side-head {
  flex: none; display: flex; align-items: center; justify-content: space-between; gap: 8px;
  height: 40px; padding: 0 14px; border-bottom: 1px solid var(--line-soft);
}
.side-title { display: flex; align-items: center; gap: 7px; font-size: 12px; font-weight: 600; color: var(--text-bright); }
.side-title :deep(svg) { color: var(--text-3); }
.side-count {
  font-style: normal; font-size: 10px; font-weight: 600; color: var(--accent);
  padding: 0 6px; border-radius: 999px; background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.side-sub { font-size: 10.5px; color: var(--text-4); }

.turns { flex: 1; min-height: 0; overflow-y: auto; padding: 10px 12px 12px; display: flex; flex-direction: column; gap: 12px; }
.turn { display: flex; flex-direction: column; gap: 6px; }
.turn-head { display: flex; align-items: center; gap: 7px; min-width: 0; }
.turn-no { flex: none; font-size: 10px; font-weight: 600; color: var(--text-4); }
.turn-q { flex: 1; min-width: 0; font-size: 11.5px; color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.turn-ms { flex: none; font-size: 10px; color: var(--text-4); }

.steps { list-style: none; margin: 0; padding: 0 0 0 3px; display: flex; flex-direction: column; }
.step { position: relative; display: flex; gap: 10px; padding: 0 0 10px; }
.step:last-child { padding-bottom: 2px; }
/* 时间线竖线 */
.step::before {
  content: ""; position: absolute; left: 8px; top: 19px; bottom: 0; width: 1px; background: var(--line);
}
.step:last-child::before { display: none; }
.step-dot {
  position: relative; z-index: 1; flex: none; width: 17px; height: 17px; margin-top: 1px; border-radius: 50%;
  display: grid; place-items: center; color: var(--ok); background: var(--bg-soft); border: 1px solid var(--line);
}
.step.running .step-dot { color: var(--accent); border-color: var(--accent-ring); background: var(--accent-wash); }
.step.bad .step-dot { color: var(--bad); border-color: color-mix(in srgb, var(--bad) 36%, transparent); }
.step-body { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.step-line { display: flex; align-items: center; gap: 6px; }
.step-name { font-size: 12px; font-weight: 600; color: var(--text-bright); white-space: nowrap; }
.step-write {
  font-style: normal; font-size: 9px; font-weight: 600; line-height: 1; padding: 2px 4px; border-radius: 4px;
  color: var(--warn-soft); background: color-mix(in srgb, var(--warn) 14%, transparent);
}
.step-ms { margin-left: auto; flex: none; font-size: 10px; color: var(--text-4); }
.step-sum { font-size: 11.5px; line-height: 1.55; color: var(--text-2); word-break: break-word; }
.step-sum.dim { color: var(--text-4); }
.step-args {
  font-family: var(--mono); font-size: 10px; color: var(--text-4); overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.step-raw { font-size: 10.5px; color: var(--text-4); }
.step-raw summary { cursor: pointer; user-select: none; width: fit-content; padding: 1px 0; }
.step-raw summary:hover { color: var(--text-2); }
.step-raw pre {
  margin: 3px 0 0; padding: 7px 9px; border-radius: 8px; overflow-x: auto;
  font-family: var(--mono); font-size: 10px; line-height: 1.55; color: var(--text-3);
  background: var(--panel); border: 1px solid var(--line-soft);
}
</style>
