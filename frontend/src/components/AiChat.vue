<script setup lang="ts">
import { nextTick, ref } from 'vue'
import { api, apiError } from '../api'
import { toast } from '../toast'
import AppIcon from './common/AppIcon.vue'

const emit = defineEmits<{ (e: 'changed'): void }>()

interface Msg { who: 'user' | 'bot'; text: string }

const messages = ref<Msg[]>([
  { who: 'bot', text: '试着说：「三号加工中心故障停机 4 小时，重新排产」或「PO20261127002 加急」。' },
])
const input = ref('')
const busy = ref(false)
const logEl = ref<HTMLDivElement>()

const SIMS = [
  { icon: 'wrench', label: '设备故障', text: 'CNC-M03 故障停机 4 小时，重新排产' },
  { icon: 'bolt', label: '订单加急', text: 'PO20261127002 加急，重新排产' },
  { icon: 'user', label: '人员缺勤', text: '张伟请假 8 小时，重新排产' },
]

function scroll() {
  nextTick(() => {
    if (logEl.value) logEl.value.scrollTo({ top: logEl.value.scrollHeight, behavior: 'smooth' })
  })
}

async function send(text?: string) {
  const t = (text ?? input.value).trim()
  if (!t || busy.value) return
  input.value = ''
  messages.value.push({ who: 'user', text: t })
  scroll()
  busy.value = true
  try {
    const { data } = await api.chat(t, true)
    messages.value.push({ who: 'bot', text: data.reply || '（无回复）' })
    if (data.executed) emit('changed')
  } catch (e) {
    messages.value.push({ who: 'bot', text: '指令执行失败：' + apiError(e) })
    toast(apiError(e), 'error')
  } finally {
    busy.value = false
    scroll()
  }
}
</script>

<template>
  <div class="chat">
    <div class="panel-head">
      <h3><AppIcon name="chat" :size="15" />自然语言调度</h3>
      <span class="tag">规则解析 · 可选大模型</span>
    </div>

    <div ref="logEl" class="log">
      <transition-group name="msg">
        <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.who">{{ m.text }}</div>
      </transition-group>
      <div v-if="busy" class="msg bot typing"><i></i><i></i><i></i></div>
    </div>

    <form class="form" @submit.prevent="send()">
      <input v-model="input" class="input" placeholder="用中文描述现场变化，例如 张伟请假 8 小时" autocomplete="off" />
      <button class="btn primary send" :disabled="busy">
        <span v-if="busy" class="spin"></span>
        <AppIcon v-else name="send" :size="14" />发送
      </button>
    </form>

    <div class="sims">
      <button v-for="s in SIMS" :key="s.label" class="sim" :disabled="busy" @click="send(s.text)">
        <AppIcon :name="s.icon" :size="13" />{{ s.label }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.chat { display: flex; flex-direction: column; }
.panel-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.panel-head h3 { margin: 0; font-size: 14px; font-weight: 600; color: var(--text-bright); display: inline-flex; align-items: center; gap: 7px; }
.panel-head h3 :deep(svg) { color: var(--accent); }
.tag { font-size: 10px; color: var(--text-4); }
.log { max-height: 230px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px; padding: 12px 2px 10px; scroll-behavior: smooth; }
.msg { max-width: 94%; padding: 8px 11px; border-radius: 12px; line-height: 1.6; font-size: 12px; white-space: pre-wrap; }
.msg.user {
  align-self: flex-end; background: color-mix(in srgb, var(--accent) 16%, transparent);
  border: 1px solid var(--accent-ring); color: var(--ink); border-bottom-right-radius: 4px;
}
.msg.bot {
  align-self: flex-start; background: var(--deep); border: 1px solid var(--line-soft);
  color: var(--text-2); border-bottom-left-radius: 4px;
}
.msg.typing { display: flex; gap: 5px; align-items: center; padding: 12px 14px; }
.msg.typing i { width: 6px; height: 6px; border-radius: 50%; background: var(--text-3); animation: blink 1.2s infinite; }
.msg.typing i:nth-child(2) { animation-delay: 0.2s; }
.msg.typing i:nth-child(3) { animation-delay: 0.4s; }
@keyframes blink { 0%, 60%, 100% { opacity: 0.3; transform: translateY(0); } 30% { opacity: 1; transform: translateY(-3px); } }
.msg-enter-active { transition: opacity 0.24s ease, transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.msg-enter-from { opacity: 0; transform: translateY(8px) scale(0.96); }
.msg-move { transition: transform 0.24s ease; }
.form { display: flex; gap: 8px; margin-top: 4px; }
.form .input { flex: 1; }
.send { flex: none; }
.sims { display: flex; gap: 7px; margin-top: 9px; }
.sim {
  flex: 1; display: inline-flex; align-items: center; justify-content: center; gap: 5px;
  font: inherit; font-size: 11px; padding: 6px 6px; cursor: pointer;
  color: var(--text-3); background: transparent; border: 1px solid var(--line); border-radius: 8px;
  transition: color 0.15s ease, border-color 0.15s ease, background 0.15s ease, transform 0.2s var(--ease-spring);
}
.sim:hover:not(:disabled) { color: var(--accent); border-color: var(--accent); background: var(--accent-wash); transform: translateY(-1px); }
.sim:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
