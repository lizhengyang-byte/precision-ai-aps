<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api, apiError } from '../api'
import AppIcon from './common/AppIcon.vue'

const route = useRoute()
const open = ref(false)
const loading = ref(false)
const input = ref('')
const sessionId = ref<string | null>(null)
const listEl = ref<HTMLElement | null>(null)
const textareaEl = ref<HTMLTextAreaElement | null>(null)
const unread = ref(false)

interface Msg {
  role: 'user' | 'assistant'
  content: string
  at: string
}

const messages = ref<Msg[]>([])

const visible = computed(() => route.name !== 'kiosk')

const QUICK = [
  { icon: 'alert', label: '最该担心哪张订单', text: '现在最该担心哪张订单？' },
  { icon: 'play', label: '交期优先排产', text: '用交期优先策略排一次产' },
  { icon: 'gauge', label: '看产能负荷', text: '看看未来 7 天的产能负荷' },
]

function now() {
  const d = new Date()
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

function welcome() {
  if (!messages.value.length) {
    messages.value.push({
      role: 'assistant',
      content: '我是车间数智排产员工，可以帮你排产、查交期与预警、报工、登记异常、看产能/OEE。直接下达指令即可，例如：“现在最该担心哪张订单”“用交期优先策略排一次产”。',
      at: now(),
    })
  }
}

function toggle() {
  open.value = !open.value
  if (open.value) {
    unread.value = false
    welcome()
    nextTick(() => {
      scrollBottom()
      textareaEl.value?.focus()
    })
  }
}

async function scrollBottom() {
  await nextTick()
  if (listEl.value) listEl.value.scrollTo({ top: listEl.value.scrollHeight, behavior: 'smooth' })
}

async function send(text?: string) {
  const content = (text ?? input.value).trim()
  if (!content || loading.value) return
  messages.value.push({ role: 'user', content, at: now() })
  input.value = ''
  loading.value = true
  await scrollBottom()
  try {
    const { data } = await api.agentChat(content, sessionId.value)
    if (data.session_id) sessionId.value = data.session_id
    messages.value.push({ role: 'assistant', content: data.reply || '(无回复)', at: now() })
  } catch (e) {
    messages.value.push({ role: 'assistant', content: `出错了：${apiError(e)}`, at: now() })
  } finally {
    loading.value = false
    if (!open.value) unread.value = true
    await scrollBottom()
  }
}

function newChat() {
  messages.value = []
  sessionId.value = null
  welcome()
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault()
    send()
  }
}

function onGlobalKey(e: KeyboardEvent) {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    if (!visible.value) return
    toggle()
  } else if (e.key === 'Escape' && open.value) {
    open.value = false
  }
}

onMounted(() => document.addEventListener('keydown', onGlobalKey))
onBeforeUnmount(() => document.removeEventListener('keydown', onGlobalKey))
</script>

<template>
  <div v-if="visible" class="chat-root">
    <!-- 收起态：悬浮按钮 -->
    <transition name="scale">
      <button v-if="!open" class="fab" title="数智员工对话（Ctrl+K）" @click="toggle">
        <span class="fab-ico">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 11.5a8.5 8.5 0 0 1-8.5 8.5 8.4 8.4 0 0 1-3.6-.8L3 20l.9-4.3A8.5 8.5 0 1 1 21 11.5z" />
            <path d="M8.5 10.5h7M8.5 13.5h4" />
          </svg>
        </span>
        <span class="fab-text">数智员工</span>
        <kbd class="fab-kbd">Ctrl K</kbd>
        <span v-if="unread" class="fab-unread"></span>
      </button>
    </transition>

    <!-- 展开态：侧边栏 -->
    <transition name="drawer">
      <aside v-if="open" class="panel">
        <header class="panel-head">
          <div class="panel-title">
            <div class="dot"></div>
            <div>
              <strong>数智员工</strong>
              <span>排产 · 产能 · 进度 智能助手</span>
            </div>
          </div>
          <div class="head-actions">
            <button class="icon-btn" v-tip="'新建会话'" aria-label="新建会话" @click="newChat">
              <AppIcon name="plus" :size="16" />
            </button>
            <button class="icon-btn" v-tip="'收起（Esc）'" aria-label="收起" @click="toggle">
              <AppIcon name="chevronRight" :size="16" />
            </button>
          </div>
        </header>

        <div ref="listEl" class="messages">
          <transition-group name="msg">
            <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.role">
              <div class="avatar" :class="m.role">
                <AppIcon :name="m.role === 'user' ? 'user' : 'ai'" :size="14" />
              </div>
              <div class="msg-body">
                <div class="bubble">{{ m.content }}</div>
                <div class="msg-time">{{ m.at }}</div>
              </div>
            </div>
          </transition-group>
          <div v-if="loading" class="msg assistant">
            <div class="avatar assistant"><AppIcon name="ai" :size="14" /></div>
            <div class="msg-body">
              <div class="bubble typing"><span></span><span></span><span></span></div>
            </div>
          </div>
        </div>

        <div v-if="messages.length < 3" class="quick">
          <button v-for="q in QUICK" :key="q.label" class="quick-chip" :disabled="loading" @click="send(q.text)">
            <AppIcon :name="q.icon" :size="13" />{{ q.label }}
          </button>
        </div>

        <footer class="composer">
          <textarea
            ref="textareaEl"
            v-model="input"
            rows="2"
            placeholder="下达指令，例如：交期优先重排一次（Enter 发送，Shift+Enter 换行）"
            @keydown="onKeydown"
          ></textarea>
          <button class="send" :disabled="loading || !input.trim()" aria-label="发送" @click="send()">
            <span v-if="loading" class="spin"></span>
            <AppIcon v-else name="send" :size="18" />
          </button>
        </footer>
      </aside>
    </transition>
  </div>
</template>

<style scoped>
.chat-root { position: fixed; z-index: 55; }

.fab {
  position: fixed; right: 24px; bottom: 24px; z-index: 55;
  display: flex; align-items: center; gap: 9px; padding: 9px 12px 9px 9px;
  border: 1px solid rgba(255, 255, 255, 0.14); border-radius: 999px;
  background: linear-gradient(135deg, var(--accent), var(--accent-soft)); color: #fff;
  font: inherit; font-size: 13px; font-weight: 600; cursor: pointer;
  box-shadow: 0 10px 30px var(--accent-ring), inset 0 1px 0 rgba(255, 255, 255, 0.25);
  transition: transform 0.24s cubic-bezier(0.34, 1.56, 0.64, 1), filter 0.16s ease, box-shadow 0.2s ease;
}
.fab:hover { filter: brightness(1.08); transform: translateY(-3px) scale(1.02); box-shadow: 0 16px 38px var(--accent-ring), inset 0 1px 0 rgba(255, 255, 255, 0.3); }
.fab:active { transform: scale(0.97); }
.fab-ico {
  width: 32px; height: 32px; border-radius: 50%; display: grid; place-items: center;
  background: rgba(255, 255, 255, 0.18);
}
.fab-ico svg { width: 18px; height: 18px; }
.fab-kbd {
  font-family: var(--mono); font-size: 10px; font-weight: 500; padding: 2px 6px; border-radius: 5px;
  background: rgba(0, 0, 0, 0.2); border: 1px solid rgba(255, 255, 255, 0.16); color: rgba(255, 255, 255, 0.86);
}
.fab-unread {
  position: absolute; top: -2px; right: -2px; width: 12px; height: 12px; border-radius: 50%;
  background: var(--bad); border: 2px solid var(--panel); animation: pulse-dot 1.4s ease-in-out infinite;
}

.panel {
  position: fixed; top: 0; right: 0; height: 100vh; width: 396px; max-width: 94vw;
  display: flex; flex-direction: column; z-index: 56;
  background: var(--panel);
  border-left: 1px solid var(--line);
  box-shadow: -24px 0 60px rgba(0, 0, 0, 0.28);
}
.drawer-enter-active, .drawer-leave-active { transition: transform 0.32s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.2s ease; }
.drawer-enter-from, .drawer-leave-to { transform: translateX(100%); opacity: 0.6; }

.panel-head {
  flex: none; display: flex; align-items: center; justify-content: space-between;
  padding: 15px 16px; border-bottom: 1px solid var(--line-soft);
  background: linear-gradient(180deg, var(--accent-wash), transparent);
}
.panel-title { display: flex; align-items: center; gap: 11px; min-width: 0; }
.panel-title .dot {
  position: relative; width: 10px; height: 10px; border-radius: 50%; flex: none;
  background: var(--info); box-shadow: 0 0 0 4px color-mix(in srgb, var(--info) 16%, transparent);
}
.panel-title .dot::after {
  content: ""; position: absolute; inset: -4px; border-radius: 50%;
  border: 1px solid var(--info); animation: ping 2.4s cubic-bezier(0, 0, 0.2, 1) infinite;
}
.panel-title strong { display: block; font-size: 14px; font-weight: 650; color: var(--text-bright); }
.panel-title span { display: block; font-size: 10px; color: var(--text-4); margin-top: 2px; }
.head-actions { display: flex; gap: 4px; }
.icon-btn {
  width: 32px; height: 32px; border-radius: 8px; border: 1px solid var(--line);
  background: transparent; color: var(--text-3); cursor: pointer; display: grid; place-items: center;
  transition: color 0.15s ease, border-color 0.15s ease, background 0.15s ease, transform 0.14s var(--ease-out);
}
.icon-btn:hover { color: var(--accent); border-color: var(--accent); background: var(--accent-wash); }
.icon-btn:active { transform: scale(0.92); }

.messages { flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 14px; scroll-behavior: smooth; }
.msg { display: flex; gap: 9px; align-items: flex-start; }
.msg.user { flex-direction: row-reverse; }
.avatar {
  width: 26px; height: 26px; border-radius: 9px; flex: none; display: grid; place-items: center;
  color: var(--text-3); background: var(--deep); border: 1px solid var(--line-soft);
}
.avatar.assistant { color: var(--accent); background: var(--accent-wash); border-color: var(--accent-ring); }
.msg-body { display: flex; flex-direction: column; gap: 3px; max-width: 82%; }
.msg.user .msg-body { align-items: flex-end; }
.bubble {
  padding: 10px 13px; border-radius: 14px; font-size: 13px; line-height: 1.72;
  white-space: pre-wrap; word-break: break-word;
}
.msg.user .bubble {
  background: linear-gradient(135deg, var(--accent), var(--accent-soft)); color: #fff;
  border-bottom-right-radius: 4px; box-shadow: 0 6px 18px var(--accent-ring);
}
.msg.assistant .bubble {
  background: var(--deep); border: 1px solid var(--line-soft); color: var(--text-bright);
  border-bottom-left-radius: 4px;
}
.msg-time { font-size: 10px; color: var(--text-4); padding: 0 4px; font-variant-numeric: tabular-nums; }

.msg-enter-active { transition: opacity 0.26s ease, transform 0.32s cubic-bezier(0.34, 1.56, 0.64, 1); }
.msg-enter-from { opacity: 0; transform: translateY(10px) scale(0.96); }
.msg-move { transition: transform 0.26s ease; }

.typing { display: flex; gap: 5px; align-items: center; padding: 14px 16px; }
.typing span { width: 6px; height: 6px; border-radius: 50%; background: var(--text-3); animation: blink 1.2s infinite; }
.typing span:nth-child(2) { animation-delay: 0.2s; }
.typing span:nth-child(3) { animation-delay: 0.4s; }
@keyframes blink { 0%, 60%, 100% { opacity: 0.3; transform: translateY(0); } 30% { opacity: 1; transform: translateY(-3px); } }

.quick { flex: none; display: flex; gap: 7px; flex-wrap: wrap; padding: 0 16px 10px; }
.quick-chip {
  display: inline-flex; align-items: center; gap: 5px; font: inherit; font-size: 11.5px; cursor: pointer;
  padding: 5px 10px; border-radius: 999px; color: var(--text-3);
  background: var(--deep); border: 1px solid var(--line-soft);
  transition: color 0.15s ease, border-color 0.15s ease, background 0.15s ease, transform 0.2s var(--ease-spring);
}
.quick-chip:hover:not(:disabled) { color: var(--accent); border-color: var(--accent-ring); background: var(--accent-wash); transform: translateY(-1px); }
.quick-chip:disabled { opacity: 0.5; cursor: not-allowed; }

.composer { flex: none; display: flex; gap: 10px; padding: 12px 14px 14px; border-top: 1px solid var(--line-soft); }
.composer textarea {
  flex: 1; resize: none; background: var(--deep); border: 1px solid var(--line); border-radius: 12px;
  color: var(--ink); font: inherit; font-size: 13px; padding: 10px 12px; line-height: 1.6;
  transition: border-color 0.16s ease, box-shadow 0.2s var(--ease-out);
}
.composer textarea:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-ring); }
.send {
  flex: none; width: 42px; height: 42px; align-self: flex-end; border-radius: 12px; border: none; cursor: pointer;
  background: linear-gradient(135deg, var(--accent), var(--accent-soft)); color: #fff; display: grid; place-items: center;
  box-shadow: 0 6px 18px var(--accent-ring);
  transition: transform 0.2s var(--ease-spring), filter 0.16s ease, opacity 0.16s ease;
}
.send:hover:not(:disabled) { filter: brightness(1.1); transform: translateY(-2px); }
.send:active:not(:disabled) { transform: scale(0.94); }
.send:disabled { opacity: 0.45; cursor: not-allowed; box-shadow: none; }

@keyframes ping { 0% { transform: scale(1); opacity: 0.7; } 80%, 100% { transform: scale(2.4); opacity: 0; } }

@media (max-width: 640px) {
  .fab-kbd { display: none; }
}
</style>
