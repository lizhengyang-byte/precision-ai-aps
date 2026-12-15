<script setup lang="ts">
import { computed, nextTick, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api, apiError } from '../api'

const route = useRoute()
const open = ref(false)
const loading = ref(false)
const input = ref('')
const sessionId = ref<string | null>(null)
const listEl = ref<HTMLElement | null>(null)

interface Msg {
  role: 'user' | 'assistant'
  content: string
}
const messages = ref<Msg[]>([])

const visible = computed(() => route.name !== 'kiosk')

function welcome() {
  if (!messages.value.length) {
    messages.value.push({
      role: 'assistant',
      content: '我是车间数智排产员工，可以帮你排产、查交期与预警、报工、登记异常、看产能/OEE。直接下达指令即可，例如：“现在最该担心哪张订单”“用交期优先策略排一次产”。',
    })
  }
}

function toggle() {
  open.value = !open.value
  if (open.value) {
    welcome()
    nextTick(scrollBottom)
  }
}

async function scrollBottom() {
  await nextTick()
  if (listEl.value) listEl.value.scrollTop = listEl.value.scrollHeight
}

async function send() {
  const text = input.value.trim()
  if (!text || loading.value) return
  messages.value.push({ role: 'user', content: text })
  input.value = ''
  loading.value = true
  await scrollBottom()
  try {
    const { data } = await api.agentChat(text, sessionId.value)
    if (data.session_id) sessionId.value = data.session_id
    messages.value.push({ role: 'assistant', content: data.reply || '(无回复)' })
  } catch (e) {
    messages.value.push({ role: 'assistant', content: `出错了：${apiError(e)}` })
  } finally {
    loading.value = false
    await scrollBottom()
  }
}

function newChat() {
  messages.value = []
  sessionId.value = null
  welcome()
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    send()
  }
}
</script>

<template>
  <div v-if="visible" class="chat-root">
    <!-- 收起态：悬浮按钮 -->
    <button v-if="!open" class="fab" title="数智员工对话" @click="toggle">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 11.5a8.5 8.5 0 0 1-8.5 8.5 8.4 8.4 0 0 1-3.6-.8L3 20l.9-4.3A8.5 8.5 0 1 1 21 11.5z" />
        <path d="M8.5 10.5h7M8.5 13.5h4" />
      </svg>
      <span>数智员工</span>
    </button>

    <!-- 展开态：侧边栏 -->
    <aside class="panel" :class="{ open }">
      <header class="panel-head">
        <div class="panel-title">
          <div class="dot"></div>
          <div>
            <strong>数智员工</strong>
            <span>排产 · 产能 · 进度 智能助手</span>
          </div>
        </div>
        <div class="head-actions">
          <button class="icon-btn" title="新建会话" @click="newChat">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 5v14M5 12h14" /></svg>
          </button>
          <button class="icon-btn" title="收起" @click="toggle">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M9 6l6 6-6 6" /></svg>
          </button>
        </div>
      </header>

      <div ref="listEl" class="messages">
        <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.role">
          <div class="bubble">{{ m.content }}</div>
        </div>
        <div v-if="loading" class="msg assistant">
          <div class="bubble typing"><span></span><span></span><span></span></div>
        </div>
      </div>

      <footer class="composer">
        <textarea
          v-model="input"
          rows="2"
          placeholder="下达指令，例如：交期优先重排一次"
          @keydown="onKeydown"
        ></textarea>
        <button class="send" :disabled="loading || !input.trim()" @click="send">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6" /></svg>
        </button>
      </footer>
    </aside>
  </div>
</template>

<style scoped>
.chat-root { position: fixed; z-index: 55; }

.fab {
  position: fixed; right: 24px; bottom: 24px; z-index: 55;
  display: flex; align-items: center; gap: 9px; padding: 12px 16px;
  border: 1px solid rgba(79, 140, 255, 0.4); border-radius: 999px;
  background: linear-gradient(135deg, #4f8cff, #3a6fe0); color: #fff;
  font: inherit; font-size: 13px; font-weight: 600; cursor: pointer;
  box-shadow: 0 10px 28px rgba(28, 61, 122, 0.5);
  transition: transform 0.15s ease, filter 0.15s ease;
}
.fab:hover { filter: brightness(1.07); transform: translateY(-2px); }
.fab svg { width: 18px; height: 18px; }

.panel {
  position: fixed; top: 0; right: 0; height: 100vh; width: 384px; max-width: 92vw;
  display: flex; flex-direction: column;
  background: linear-gradient(180deg, #0f1a2c, #0b1424);
  border-left: 1px solid var(--line);
  box-shadow: -18px 0 50px rgba(0, 0, 0, 0.45);
  transform: translateX(100%); transition: transform 0.24s ease;
}
.panel.open { transform: translateX(0); }

.panel-head {
  flex: none; display: flex; align-items: center; justify-content: space-between;
  padding: 15px 16px; border-bottom: 1px solid var(--line-soft);
}
.panel-title { display: flex; align-items: center; gap: 11px; min-width: 0; }
.panel-title .dot {
  width: 10px; height: 10px; border-radius: 50%; flex: none;
  background: #22d3ee; box-shadow: 0 0 0 4px rgba(34, 211, 238, 0.15);
}
.panel-title strong { display: block; font-size: 14px; font-weight: 650; }
.panel-title span { display: block; font-size: 10px; color: var(--faint); margin-top: 2px; }
.head-actions { display: flex; gap: 4px; }
.icon-btn {
  width: 32px; height: 32px; border-radius: 8px; border: 1px solid var(--line);
  background: transparent; color: var(--muted); cursor: pointer; display: grid; place-items: center;
  transition: all 0.15s ease;
}
.icon-btn:hover { color: var(--ink); border-color: var(--accent); }
.icon-btn svg { width: 16px; height: 16px; }

.messages { flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 12px; }
.msg { display: flex; }
.msg.user { justify-content: flex-end; }
.bubble {
  max-width: 86%; padding: 10px 13px; border-radius: 13px; font-size: 13px; line-height: 1.7;
  white-space: pre-wrap; word-break: break-word;
}
.msg.user .bubble { background: linear-gradient(135deg, #4f8cff, #3a6fe0); color: #fff; border-bottom-right-radius: 4px; }
.msg.assistant .bubble { background: #16233a; border: 1px solid var(--line-soft); color: #dbe7f7; border-bottom-left-radius: 4px; }

.typing { display: flex; gap: 5px; align-items: center; padding: 14px 16px; }
.typing span { width: 6px; height: 6px; border-radius: 50%; background: var(--muted); animation: blink 1.2s infinite; }
.typing span:nth-child(2) { animation-delay: 0.2s; }
.typing span:nth-child(3) { animation-delay: 0.4s; }
@keyframes blink { 0%, 60%, 100% { opacity: 0.3; } 30% { opacity: 1; } }

.composer { flex: none; display: flex; gap: 10px; padding: 12px 14px; border-top: 1px solid var(--line-soft); }
.composer textarea {
  flex: 1; resize: none; background: #0f1a2b; border: 1px solid var(--line); border-radius: 11px;
  color: #dbe7f7; font: inherit; font-size: 13px; padding: 10px 12px; line-height: 1.6;
}
.composer textarea:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 3px rgba(79, 140, 255, 0.15); }
.send {
  flex: none; width: 40px; height: 40px; border-radius: 11px; border: none; cursor: pointer;
  background: linear-gradient(135deg, #4f8cff, #3a6fe0); color: #fff; display: grid; place-items: center;
}
.send:disabled { opacity: 0.45; cursor: not-allowed; }
.send svg { width: 18px; height: 18px; }
</style>
