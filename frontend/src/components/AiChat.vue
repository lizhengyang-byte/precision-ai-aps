<script setup lang="ts">
import { nextTick, ref } from 'vue'
import { api, apiError } from '../api'
import { toast } from '../toast'

const emit = defineEmits<{ (e: 'changed'): void }>()

interface Msg { who: 'user' | 'bot'; text: string }

const messages = ref<Msg[]>([
  { who: 'bot', text: '试着说：「三号加工中心故障停机 4 小时，重新排产」或「PO20261127002 加急」。' },
])
const input = ref('')
const busy = ref(false)
const logEl = ref<HTMLDivElement>()

const SIMS = [
  { label: '设备故障', text: 'CNC-M03 故障停机 4 小时，重新排产' },
  { label: '订单加急', text: 'PO20261127002 加急，重新排产' },
  { label: '人员缺勤', text: '张伟请假 8 小时，重新排产' },
]

function scroll() {
  nextTick(() => {
    if (logEl.value) logEl.value.scrollTop = logEl.value.scrollHeight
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
      <h3>自然语言调度</h3>
      <span class="tag">规则解析 · 可选大模型</span>
    </div>

    <div ref="logEl" class="log">
      <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.who">{{ m.text }}</div>
      <div v-if="busy" class="msg bot typing">正在执行…</div>
    </div>

    <form class="form" @submit.prevent="send()">
      <input v-model="input" class="input" placeholder="用中文描述现场变化，例如 张伟请假 8 小时" autocomplete="off" />
      <button class="btn primary send" :disabled="busy">发送</button>
    </form>

    <div class="sims">
      <button v-for="s in SIMS" :key="s.label" class="btn ghost sm sim" :disabled="busy" @click="send(s.text)">{{ s.label }}</button>
    </div>
  </div>
</template>

<style scoped>
.chat { display: flex; flex-direction: column; }
.panel-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.panel-head h3 { margin: 0; font-size: 14px; font-weight: 600; }
.tag { font-size: 10px; color: var(--faint); }
.log { max-height: 220px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px; padding: 10px 2px; }
.msg { max-width: 94%; padding: 8px 11px; border-radius: 11px; line-height: 1.55; font-size: 12px; white-space: pre-wrap; }
.msg.user { align-self: flex-end; background: color-mix(in srgb, var(--accent) 16%, transparent); border: 1px solid var(--accent-ring); color: var(--ink); }
.msg.bot { align-self: flex-start; background: var(--deep); border: 1px solid var(--line-soft); color: var(--text-2); }
.msg.typing { color: var(--faint); }
.form { display: flex; gap: 8px; margin-top: 8px; }
.form .input { flex: 1; }
.send { flex: none; }
.sims { display: flex; gap: 8px; margin-top: 8px; }
.sim { flex: 1; padding: 6px 8px; font-size: 11px; justify-content: center; }
</style>
