<script setup lang="ts">
import { computed, inject, nextTick, ref, watch } from 'vue'
import { agentChatKey } from './keys'
import AgentMessage from './AgentMessage.vue'
import AgentComposer from './AgentComposer.vue'

const chat = inject(agentChatKey)!

const scroller = ref<HTMLElement | null>(null)
const composer = ref<InstanceType<typeof AgentComposer> | null>(null)
const stick = ref(true)

const empty = computed(() => !chat.messages.length)

const SUGGESTIONS = [
  { icon: 'alert', title: '最该担心哪张订单', text: '现在最该担心哪张订单？', hint: '风险雷达' },
  { icon: 'play', title: '交期优先排产', text: '用交期优先策略排一次产', hint: '需要可执行权限' },
  { icon: 'gauge', title: '看产能负荷', text: '看看未来 7 天的产能负荷', hint: '产能预测' },
  { icon: 'clipboard', title: '今天派了什么工', text: '今天的派工单有哪些？', hint: '派工单' },
]

function onScroll() {
  const el = scroller.value
  if (!el) return
  stick.value = el.scrollHeight - el.scrollTop - el.clientHeight < 90
}

async function scrollBottom(force = false) {
  await nextTick()
  const el = scroller.value
  if (el && (force || stick.value)) el.scrollTop = el.scrollHeight
}

function ask(text: string) {
  if (chat.streaming) return
  void chat.send(text)
}

function focus() {
  composer.value?.focus()
}

defineExpose({ focus, scrollBottom })

// 新消息或增量到达时跟随到底部
watch(
  () => [chat.messages.length, chat.messages.at(-1)?.content.length, chat.statusText],
  () => scrollBottom(),
)
</script>

<template>
  <div class="pane" :class="{ empty }">
    <div ref="scroller" class="thread" @scroll.passive="onScroll">
      <!-- 欢迎态：问候语居中，输入框紧随其后 -->
      <div v-if="empty" class="welcome">
        <div class="welcome-mark"><SvgIcon icon="ai" class="text-22px" /></div>
        <h1>我们来试试吧</h1>
        <p>问交期、看预警、查产能，或直接下达排产指令</p>
      </div>

      <div v-else class="thread-inner">
        <AgentMessage v-for="(m, i) in chat.messages" :key="i" :msg="m" />
        <div v-if="chat.streaming" class="status-row">
          <span class="wb-typing"><i></i><i></i><i></i></span>
          <span class="status-text">{{ chat.statusText || '正在输出' }}</span>
          <span class="status-sec wb-num">{{ chat.elapsed }}s</span>
        </div>
      </div>
    </div>

    <div class="dock">
      <AgentComposer ref="composer" @sent="scrollBottom(true)" />

      <div v-if="empty" class="suggestions">
        <button
          v-for="s in SUGGESTIONS"
          :key="s.title"
          class="suggestion"
          :disabled="chat.streaming"
          @click="ask(s.text)"
        >
          <span class="suggestion-ico"><SvgIcon :icon="s.icon" class="text-15px" /></span>
          <span class="suggestion-text">
            <strong>{{ s.title }}</strong>
            <em>{{ s.hint }}</em>
          </span>
          <SvgIcon icon="arrowRight" class="text-13px suggestion-arrow" />
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.pane { flex: 1; min-height: 0; display: flex; flex-direction: column; }
.thread { flex: 1; min-height: 0; overflow-y: auto; scroll-behavior: smooth; }
.thread-inner {
  width: 100%; max-width: var(--thread-w); margin: 0 auto; padding: 26px 28px 18px;
  display: flex; flex-direction: column; gap: 26px;
}

/* 欢迎态：整体垂直居中 */
.pane.empty { justify-content: center; }
.pane.empty .thread { flex: none; overflow: visible; }
.pane.empty .dock { flex: none; }

.welcome { text-align: center; padding: 0 24px 18px; }
.welcome-mark {
  width: 46px; height: 46px; margin: 0 auto 14px; border-radius: 14px; display: grid; place-items: center; color: #fff;
  background: linear-gradient(135deg, var(--accent), var(--accent-soft));
  box-shadow: 0 10px 28px var(--accent-ring), inset 0 1px 0 rgba(255, 255, 255, 0.28);
}
.welcome h1 {
  margin: 0; font-size: 30px; font-weight: 750; letter-spacing: 0.5px; color: var(--text-bright); line-height: 1.3;
}
.welcome p { margin: 8px 0 0; font-size: 13px; color: var(--text-3); }

.dock { flex: none; padding: 0 28px 18px; }
.dock > :deep(*) { width: 100%; max-width: var(--thread-w); margin: 0 auto; }

/* 快捷例句 */
.suggestions {
  display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin-top: 14px;
}
.suggestion {
  display: flex; align-items: center; gap: 10px; padding: 10px 12px; text-align: left; cursor: pointer;
  border-radius: 12px; border: 1px solid var(--line-soft); background: var(--panel);
  color: var(--text-2); font: inherit;
  transition: border-color 0.16s ease, background 0.16s ease, transform 0.2s var(--ease-out), box-shadow 0.2s var(--ease-out);
}
.suggestion:hover:not(:disabled) {
  border-color: var(--accent-ring); background: var(--accent-wash); transform: translateY(-1px); box-shadow: var(--shadow-xs);
}
.suggestion:active:not(:disabled) { transform: scale(0.985); }
.suggestion:disabled { opacity: 0.5; cursor: not-allowed; }
.suggestion-ico {
  width: 28px; height: 28px; flex: none; border-radius: 9px; display: grid; place-items: center;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.suggestion-text { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.suggestion-text strong { font-size: 12.5px; font-weight: 600; color: var(--text-bright); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.suggestion-text em { font-style: normal; font-size: 10.5px; color: var(--text-4); }
.suggestion-arrow { flex: none; color: var(--text-4); opacity: 0; transform: translateX(-4px); transition: opacity 0.16s ease, transform 0.2s var(--ease-out); }
.suggestion:hover .suggestion-arrow { opacity: 1; transform: none; color: var(--accent); }

/* 状态行 */
.status-row { display: flex; align-items: center; gap: 9px; padding-left: 38px; font-size: 11.5px; color: var(--text-4); }
.status-text { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.status-sec { flex: none; }

@media (max-width: 760px) {
  .thread-inner { padding: 18px 14px 12px; gap: 20px; }
  .dock { padding: 0 12px 12px; }
  .welcome h1 { font-size: 24px; }
  .suggestions { grid-template-columns: 1fr; }
  .status-row { padding-left: 0; }
}
</style>
