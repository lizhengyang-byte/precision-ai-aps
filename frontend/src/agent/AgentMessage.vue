<script setup lang="ts">
import { computed } from 'vue'
import { toast } from '../toast'
import { renderMarkdown, healMarkdown } from '../utils/markdown'
import { engineLabel, type Msg } from './useAgentChat'
import { contextIcon } from './context'
import { WRITE_TOOLS } from './toolMeta'

const props = defineProps<{ msg: Msg }>()

const isUser = computed(() => props.msg.role === 'user')
const md = (text: string, streaming = false) => renderMarkdown(streaming ? healMarkdown(text) : text)

const toolTagType = (t: NonNullable<Msg['tools']>[number]): 'info' | 'default' | 'error' =>
  t.state === 'running' ? 'info' : t.ok ? 'default' : 'error'

async function copy() {
  try {
    await navigator.clipboard.writeText(props.msg.content)
    toast('已复制到剪贴板', 'success')
  } catch {
    toast('复制失败', 'error')
  }
}
</script>

<template>
  <!-- 用户：右侧胶囊 -->
  <div v-if="isUser" class="turn user">
    <div v-if="msg.contexts?.length" class="ctx-row">
      <NTooltip v-for="c in msg.contexts" :key="c.kind + c.id" placement="top">
        <template #trigger>
          <span class="ctx-chip"><SvgIcon :icon="contextIcon(c.kind)" class="text-12px" />{{ c.label }}</span>
        </template>
        {{ c.detail || '' }}
      </NTooltip>
    </div>
    <div class="bubble">{{ msg.content }}</div>
    <div class="meta"><span class="wb-num">{{ msg.at }}</span></div>
  </div>

  <!-- 助手：左侧头像 + 文档式正文（不用气泡） -->
  <div v-else class="turn assistant">
    <div class="avatar" :class="{ busy: msg.streaming }"><SvgIcon icon="ai" class="text-15px" /></div>
    <div class="body">
      <div v-if="msg.tools?.length" class="tools">
        <NTooltip v-for="(t, j) in msg.tools" :key="j" placement="top" :disabled="!t.summary">
          <template #trigger>
            <NTag size="small" round :bordered="false" :type="toolTagType(t)" class="tool">
              <template #icon>
                <span v-if="t.state === 'running'" class="wb-spin" style="width: 10px; height: 10px; border-width: 1.5px"></span>
                <SvgIcon v-else :icon="t.ok ? 'check' : 'alert'" class="text-11px" />
              </template>
              <span class="tool-label">{{ t.label }}</span>
              <em v-if="WRITE_TOOLS.has(t.name)" class="tool-write">写</em>
              <span v-if="t.summary" class="tool-sum">{{ t.summary }}</span>
              <span v-if="t.ms" class="tool-ms wb-num">{{ t.ms }}ms</span>
            </NTag>
          </template>
          {{ t.summary }}
        </NTooltip>
      </div>

      <div v-if="msg.content" class="content md-body" :class="{ streaming: msg.streaming }">
        <div v-html="md(msg.content, msg.streaming)"></div>
        <span v-if="msg.streaming" class="md-caret"></span>
      </div>
      <div v-else-if="msg.streaming" class="typing"><span class="wb-typing"><i></i><i></i><i></i></span></div>

      <div v-if="msg.error" class="notice error"><SvgIcon icon="alert" class="text-13px" />{{ msg.error }}</div>
      <div v-else-if="msg.stopped" class="notice"><SvgIcon icon="stop" class="text-11px" />已停止生成</div>

      <details v-if="msg.reasoning" class="reasoning">
        <summary><SvgIcon icon="chevronRight" class="text-11px" />思考过程</summary>
        <div class="md-body sm" v-html="md(msg.reasoning)"></div>
      </details>

      <div class="meta">
        <span class="wb-num">{{ msg.at }}</span>
        <NTag v-if="msg.engine" size="tiny" :bordered="false">{{ engineLabel(msg.engine) }}</NTag>
        <NTag v-if="msg.mode === 'read'" size="tiny" :bordered="false">
          <template #icon><SvgIcon icon="lock" class="text-9px" /></template>
          只读
        </NTag>
        <span v-if="msg.seconds" class="wb-num">{{ msg.seconds }}s</span>
        <NButton v-if="msg.content && !msg.streaming" quaternary size="tiny" class="mini-btn" @click="copy">
          <template #icon><SvgIcon icon="copy" class="text-11px" /></template>
          复制
        </NButton>
      </div>
    </div>
  </div>
</template>

<style scoped>
.turn { display: flex; flex-direction: column; min-width: 0; }

/* ---- 用户 ---- */
.turn.user { align-items: flex-end; gap: 5px; }
.bubble {
  max-width: min(78%, 560px); padding: 9px 14px; border-radius: 18px; border-bottom-right-radius: 6px;
  font-size: 13.5px; line-height: 1.7; white-space: pre-wrap; word-break: break-word;
  color: var(--text-bright); background: var(--bg-soft); border: 1px solid var(--line-soft);
}
.ctx-row { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 5px; }
.ctx-chip {
  display: inline-flex; align-items: center; gap: 4px; padding: 2px 8px; border-radius: 999px;
  font-size: 10.5px; color: var(--text-3); background: var(--panel); border: 1px solid var(--line-soft);
}
.ctx-chip :deep(svg) { color: var(--accent); }

/* ---- 助手 ---- */
.turn.assistant { flex-direction: row; align-items: flex-start; gap: 14px; }
.avatar {
  width: 28px; height: 28px; flex: none; border-radius: 9px; display: grid; place-items: center; margin-top: 1px;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
  transition: box-shadow 0.2s ease;
}
.avatar.busy { box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent) 12%, transparent); }
.body { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 8px; }
.content { min-width: 0; }

.typing { height: 22px; display: flex; align-items: center; }

/* 工具调用芯片 */
.tools { display: flex; flex-wrap: wrap; gap: 5px; }
.tool { max-width: 100%; font-size: 11px; }
.tool-label { font-weight: 600; white-space: nowrap; }
.tool-write {
  font-style: normal; font-size: 9px; font-weight: 600; line-height: 1; padding: 2px 4px; border-radius: 4px;
  color: var(--warn-soft); background: color-mix(in srgb, var(--warn) 14%, transparent);
}
.tool-sum { color: var(--text-4); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 220px; }
.tool-ms { color: var(--text-4); font-size: 10px; }

.notice {
  display: inline-flex; align-items: center; gap: 6px; align-self: flex-start;
  padding: 4px 10px; border-radius: 999px; font-size: 11px; color: var(--text-4);
  background: var(--bg-soft); border: 1px solid var(--line-soft);
}
.notice.error {
  border-radius: 10px; color: var(--bad); padding: 6px 10px;
  background: color-mix(in srgb, var(--bad) 9%, transparent);
  border-color: color-mix(in srgb, var(--bad) 28%, transparent);
}

/* 思考过程 */
.reasoning { font-size: 11.5px; color: var(--text-4); }
.reasoning summary {
  display: inline-flex; align-items: center; gap: 4px; cursor: pointer; user-select: none;
  padding: 2px 6px; margin-left: -6px; border-radius: 6px; list-style: none; transition: color 0.14s ease, background 0.14s ease;
}
.reasoning summary::-webkit-details-marker { display: none; }
.reasoning summary :deep(svg) { transition: transform 0.18s var(--ease-out); }
.reasoning[open] summary :deep(svg) { transform: rotate(90deg); }
.reasoning summary:hover { color: var(--text-2); background: var(--hover); }
.reasoning .md-body { margin-top: 5px; padding: 9px 12px; border-radius: 10px; background: var(--bg-soft); border: 1px dashed var(--line); }

/* 元信息 */
.meta { display: flex; align-items: center; gap: 8px; font-size: 10.5px; color: var(--text-4); min-height: 18px; }
.mini-btn { opacity: 0; transition: opacity 0.15s ease; font-size: 10.5px; }
.turn:hover .mini-btn { opacity: 1; }

@media (max-width: 760px) {
  .turn.assistant { gap: 10px; }
  .bubble { max-width: 88%; }
  .tool-sum { max-width: 120px; }
  .mini-btn { opacity: 1; }
}
</style>
