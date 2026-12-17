<script setup lang="ts">
import { computed, h, inject, nextTick, ref, watch } from 'vue'
import { NText, type DropdownOption } from 'naive-ui'
import { toast } from '../toast'
import { agentChatKey } from './keys'
import { ENGINES } from './useAgentChat'
import { contextIcon, refKey, type ContextRef } from './context'
import { ensureContextData } from './useContextData'
import { markDone } from './onboarding'
import AgentContextPicker from './AgentContextPicker.vue'

const emit = defineEmits<{ (e: 'sent'): void }>()

const chat = inject(agentChatKey)!

const inputRef = ref<InstanceType<typeof import('naive-ui').NInput> | null>(null)
const pickerShow = ref(false)
const root = ref<HTMLElement | null>(null)

const canSend = computed(() => chat.draft.trim().length > 0 && !chat.streaming)
const engineName = computed(() => ENGINES.find((e) => e.key === chat.engine)?.label ?? '')
const engineTip = computed(() => ENGINES.find((e) => e.key === chat.engine)?.tip ?? '')

const engineNote = computed(() => {
  if (!chat.runtime.loaded) return ''
  if (!chat.runtime.llmReady) return '未配置大模型，回复由确定性规则给出'
  return `${chat.runtime.source ? chat.runtime.source + ' · ' : ''}${chat.runtime.model}`
})

function optionLabel(title: string, description: string) {
  return () => h('div', { class: 'composer-dropdown-option' }, [
    h('span', { class: 'composer-dropdown-option__title' }, title),
    h(NText, { depth: 3, class: 'composer-dropdown-option__description' }, () => description),
  ])
}

const modeOptions = computed<DropdownOption[]>(() => [
  { label: optionLabel('只读', '只能查询与分析'), key: 'read' },
  { label: optionLabel('可执行', '允许排产 / 报工 / 登记异常'), key: 'write' },
])

const engineOptions = computed<DropdownOption[]>(() =>
  ENGINES.map((e) => ({
    label: optionLabel(e.label, e.key === 'auto' ? '自动选择' : e.key === 'local' ? '内置循环' : '多轮会话'),
    key: e.key,
  })),
)

function focus() {
  inputRef.value?.focus()
}

function submit() {
  if (!canSend.value) return
  emit('sent')
  void chat.send(chat.draft)
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault()
    submit()
  }
}

function onPickerShow(show: boolean) {
  if (show) void ensureContextData()
}

function addContext(ref: ContextRef) {
  if (!chat.contexts.some((c) => refKey(c) === refKey(ref))) chat.contexts.push(ref)
  pickerShow.value = false
  markDone('ctx')
  focus()
}

function removeContext(ref: ContextRef) {
  chat.contexts = chat.contexts.filter((c) => refKey(c) !== refKey(ref))
}

function onSelectMode(key: string | number) {
  const mode = key as 'read' | 'write'
  if (chat.mode !== mode) {
    chat.setMode(mode)
    toast(mode === 'read' ? '已切到只读：只能查询与分析' : '已切到可执行：允许排产、报工、登记异常', 'info')
    if (mode === 'write') markDone('write')
  }
}

function onSelectEngine(key: string | number) {
  const k = String(key)
  if (chat.engine !== k) {
    chat.setEngine(k)
    toast(`对话引擎：${ENGINES.find((e) => e.key === k)?.label ?? k}`, 'info')
  }
}

watch(
  () => chat.draft,
  () => nextTick(),
)

defineExpose({ focus })
</script>

<template>
  <div ref="root" class="composer">
    <!-- 上下文芯片行 -->
    <div v-if="chat.contexts.length" class="ctx-line">
      <NTag
        v-for="c in chat.contexts"
        :key="refKey(c)"
        round
        size="small"
        closable
        :type="'primary'"
        @close="removeContext(c)"
      >
        <template #icon>
          <SvgIcon :icon="contextIcon(c.kind)" class="text-12px" />
        </template>
        {{ c.label }}
      </NTag>
    </div>

    <NInput
      ref="inputRef"
      v-model:value="chat.draft"
      type="textarea"
      :autosize="{ minRows: 2, maxRows: 8 }"
      :bordered="false"
      placeholder="下达指令，例如：现在最该担心哪张订单？"
      class="composer-input"
      @keydown="onKeydown"
    />

    <div class="toolbar">
      <div class="tb-left">
        <!-- 引用上下文 -->
        <NPopover
          v-model:show="pickerShow"
          trigger="click"
          placement="top-start"
          :width="360"
          raw
          content-class="agent-context-popover"
          @update:show="onPickerShow"
        >
          <template #trigger>
            <NButton quaternary circle size="small" class="tb-ctrl" title="引用上下文：订单 / 设备 / 人员 / 当前版本">
              <template #icon>
                <SvgIcon icon="plus" class="text-16px" />
              </template>
            </NButton>
          </template>
          <AgentContextPicker :selected="chat.contexts" @pick="addContext" @close="pickerShow = false" />
        </NPopover>

        <!-- 权限模式 -->
        <NDropdown
          trigger="click"
          placement="top-start"
          :options="modeOptions"
          :value="chat.mode"
          @select="onSelectMode"
        >
          <NButton
            quaternary
            size="small"
            class="tb-ctrl mode"
            :class="chat.mode"
            :title="chat.mode === 'read' ? '只读：只能查询与分析，点此切换' : '可执行：允许排产、报工、登记异常，点此切换'"
          >
            {{ chat.mode === 'read' ? '只读' : '可执行' }}
          </NButton>
        </NDropdown>

        <span v-if="engineNote" class="tb-note" :title="engineNote">{{ engineNote }}</span>
      </div>

      <div class="tb-right">
        <span class="tb-hint">Enter 发送 · Shift+Enter 换行</span>

        <!-- 引擎选择 -->
        <NDropdown
          trigger="click"
          placement="top-end"
          :options="engineOptions"
          :value="chat.engine"
          @select="onSelectEngine"
        >
          <NButton quaternary size="small" class="tb-ctrl engine" :title="engineTip">
            <SvgIcon icon="cpu" class="text-13px" />
            {{ engineName }}
            <SvgIcon icon="chevronDown" class="text-11px tb-caret" />
          </NButton>
        </NDropdown>

        <NButton v-if="chat.streaming" circle size="small" type="error" quaternary class="send stop" title="停止生成" @click="chat.stop()">
          <template #icon><SvgIcon icon="stop" class="text-15px" /></template>
        </NButton>
        <NButton v-else circle size="small" type="primary" class="send" :disabled="!canSend" title="发送" @click="submit">
          <template #icon><SvgIcon icon="arrowUp" class="text-16px" /></template>
        </NButton>
      </div>
    </div>
  </div>
</template>

<style>
/* 下拉挂到 body，样式不能放在 scoped 里 */
.composer-dropdown-option { display: flex; flex-direction: column; gap: 2px; padding: 3px 0; }
.composer-dropdown-option__title { font-size: 13px; line-height: 1.35; color: var(--text-bright); }
.composer-dropdown-option__description { font-size: 11px; line-height: 1.35; }

/* raw Popover 不带容器样式，需显式提供不透明背景，避免透出下面的对话内容。 */
.agent-context-popover {
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--panel);
  box-shadow: var(--shadow-pop);
  isolation: isolate;
}
</style>

<style scoped>
.composer {
  position: relative; display: flex; flex-direction: column; gap: 6px;
  padding: 10px 10px 8px 12px; border-radius: 18px;
  background: var(--panel); border: 1px solid var(--line);
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04), 0 8px 28px rgba(16, 24, 40, 0.06);
  transition: border-color 0.16s ease, box-shadow 0.2s ease;
}
html.dark .composer { box-shadow: 0 1px 2px rgba(2, 6, 16, 0.4), 0 10px 34px rgba(2, 6, 16, 0.35); }
.composer:focus-within { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-ring), 0 10px 34px var(--accent-ring); }

.ctx-line { display: flex; flex-wrap: wrap; gap: 5px; }

.composer-input :deep(.n-input__textarea-el) {
  font-size: 14px; line-height: 1.65; color: var(--ink); padding: 2px 2px 0;
}
.composer-input :deep(.n-input__textarea-el::placeholder) { color: var(--text-4); }

.toolbar { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.tb-left, .tb-right { display: flex; align-items: center; gap: 6px; min-width: 0; }

.tb-ctrl { font-size: 12px; }
.tb-ctrl.mode.write { color: var(--warn-soft); }
.tb-caret { opacity: 0.7; }

.tb-note {
  min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  font-size: 11px; color: var(--text-4); padding-left: 2px;
}
.tb-hint { font-size: 10.5px; color: var(--text-4); white-space: nowrap; }

.send { color: #fff; box-shadow: 0 4px 14px var(--accent-ring); }
.send.stop { color: var(--bad); }

@media (max-width: 760px) {
  .tb-hint, .tb-note { display: none; }
  .composer { border-radius: 16px; padding: 10px 10px 8px 10px; }
}
</style>
