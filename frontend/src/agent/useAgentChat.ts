// 数智员工对话状态与动作（由原 ChatSidebar 抽出并扩展）。
// 一个工作台只实例化一次，由 AgentWorkbench provide 给各子组件。

import { reactive, ref } from 'vue'
import { agentChatStream, api, apiError, type AgentEvent } from '../api'
import { toast } from '../toast'
import { buildContextLine, parseContextLine, type ContextRef } from './context'
import type { ChatMessageItem, ChatSessionItem } from '../types'

export interface ToolChip {
  name: string
  label: string
  state: 'running' | 'done'
  ok: boolean
  ms: number
  summary: string
  args?: Record<string, any>
}

export interface Msg {
  role: 'user' | 'assistant'
  content: string
  at: string
  streaming?: boolean
  tools?: ToolChip[]
  reasoning?: string
  error?: string
  stopped?: boolean
  engine?: string
  seconds?: number
  /** 用户消息携带的上下文引用 */
  contexts?: ContextRef[]
  /** 本轮权限模式 */
  mode?: 'read' | 'write'
}

export const ENGINES = [
  { key: 'auto', label: '自动', tip: '优先扩展引擎（opencode），不可用或未启用时使用内置循环' },
  { key: 'local', label: '内置', tip: '内置智能体循环：token 级流式输出 + 工具进度' },
  { key: 'opencode', label: '扩展', tip: '扩展引擎：多轮会话 + 工具权限自动放行' },
]

export const engineLabel = (key?: string) =>
  ENGINES.find((e) => e.key === key)?.label ?? (key === 'rules' ? '规则' : key || '')

export type AgentMode = 'read' | 'write'

export interface AgentChatHooks {
  onToolDone?: (name: string, ok: boolean) => void
  /** 会话被清空或整体替换（新建 / 打开历史）后触发，用于让产出面板重新推导 */
  onReset?: () => void
  onTurnEnd?: (ok: boolean) => void
}

export function useAgentChat(hooks: AgentChatHooks = {}) {
  const sessions = ref<ChatSessionItem[]>([])
  const sessionsLoading = ref(false)
  const messages = ref<Msg[]>([])
  const chatId = ref<number | null>(null)
  const sessionId = ref<string | null>(null)
  const streaming = ref(false)
  const statusText = ref('')
  const elapsed = ref(0)
  const engine = ref<string>(localStorage.getItem('aps_agent_engine') || 'auto')
  const mode = ref<AgentMode>((localStorage.getItem('aps_agent_mode') as AgentMode) || 'read')
  const contexts = ref<ContextRef[]>([])
  /** 输入框草稿：左栏工具箱点按后填入示例指令 */
  const draft = ref('')
  /** 运行环境：是否配了大模型、当前模型与 API 源（来自 /api/ai/config） */
  const runtime = ref({ loaded: false, llmReady: false, model: '', source: '' })

  let controller: AbortController | null = null
  let timer: ReturnType<typeof setInterval> | undefined

  const now = () => {
    const d = new Date()
    return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
  }

  function setMode(next: AgentMode) {
    mode.value = next
    localStorage.setItem('aps_agent_mode', next)
  }

  function setEngine(next: string) {
    engine.value = next
    localStorage.setItem('aps_agent_engine', next)
  }

  function upsertTool(m: Msg, e: AgentEvent) {
    const list = m.tools || (m.tools = [])
    const running = list.find((t) => t.name === e.name && t.state === 'running')
    if (running) {
      running.state = e.state === 'done' ? 'done' : 'running'
      running.ok = e.ok !== false
      running.ms = e.ms || 0
      running.summary = e.summary || ''
      running.args = e.args || running.args
    } else {
      list.push({
        name: e.name,
        label: e.label || e.name,
        state: e.state === 'done' ? 'done' : 'running',
        ok: e.ok !== false,
        ms: e.ms || 0,
        summary: e.summary || '',
        args: e.args || undefined,
      })
    }
    if (e.state === 'done') hooks.onToolDone?.(e.name, e.ok !== false)
  }

  function onEvent(m: Msg, e: AgentEvent) {
    switch (e.type) {
      case 'start':
        m.engine = e.engine
        if (e.chat_id) chatId.value = e.chat_id
        if (e.mode === 'read' || e.mode === 'write') m.mode = e.mode
        statusText.value = e.engine === 'opencode' ? '扩展引擎处理中' : '正在思考'
        break
      case 'session':
        if (e.session_id) sessionId.value = e.session_id
        if (e.chat_id) chatId.value = e.chat_id
        break
      case 'status':
        if (e.phase === 'heartbeat') statusText.value = `仍在处理（${e.seconds}s）`
        else if (e.message) statusText.value = e.message
        else statusText.value = '正在思考'
        break
      case 'reasoning':
        m.reasoning = (m.reasoning || '') + e.text
        break
      case 'delta':
        m.content += e.text
        statusText.value = ''
        break
      case 'tool':
        upsertTool(m, e)
        statusText.value = e.state === 'running' ? `正在调用 ${e.label || e.name}` : ''
        break
      case 'error':
        m.error = e.message
        statusText.value = ''
        break
      case 'done':
        if (!m.content && e.reply) m.content = e.reply
        m.engine = e.engine || m.engine
        m.seconds = e.seconds
        if (e.session_id) sessionId.value = e.session_id
        if (e.chat_id) chatId.value = e.chat_id
        statusText.value = ''
        break
    }
  }

  function startTimer() {
    elapsed.value = 0
    stopTimer()
    timer = setInterval(() => elapsed.value++, 1000)
  }

  function stopTimer() {
    if (timer) clearInterval(timer)
    timer = undefined
  }

  /** 发送一条消息；refs 为本轮附带的上下文引用（不传则用当前选中的芯片） */
  async function send(text: string, refs: ContextRef[] = contexts.value) {
    const content = (text || '').trim()
    if (!content || streaming.value) return
    if (text === draft.value) draft.value = ''

    const wire = buildContextLine(refs) + content
    messages.value.push({ role: 'user', content, at: now(), contexts: refs.length ? refs.slice() : undefined })
    contexts.value = []
    messages.value.push({ role: 'assistant', content: '', at: now(), streaming: true, tools: [], mode: mode.value })
    const msg = messages.value[messages.value.length - 1]

    streaming.value = true
    statusText.value = '正在思考'
    startTimer()
    controller = new AbortController()

    let ok = true
    try {
      await agentChatStream(wire, {
        sessionId: sessionId.value,
        chatId: chatId.value,
        engine: engine.value,
        mode: mode.value,
        signal: controller.signal,
        onEvent: (e) => onEvent(msg, e),
      })
      if (!msg.content && !msg.error) msg.content = '（无回复）'
    } catch (err) {
      ok = false
      if ((err as Error)?.name === 'AbortError') {
        msg.stopped = true
      } else {
        msg.error = apiError(err)
      }
    } finally {
      msg.streaming = false
      streaming.value = false
      statusText.value = ''
      stopTimer()
      controller = null
      void loadSessions()
      hooks.onTurnEnd?.(ok && !msg.error)
    }
  }

  function stop() {
    controller?.abort()
  }

  function newChat() {
    controller?.abort()
    messages.value = []
    chatId.value = null
    sessionId.value = null
    statusText.value = ''
    hooks.onReset?.()
  }

  // ---- 历史会话 ----

  const timeOf = (iso: string) => {
    const d = new Date(iso)
    if (Number.isNaN(d.getTime())) return ''
    return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
  }

  async function loadSessions() {
    sessionsLoading.value = true
    try {
      const { data } = await api.chatSessions()
      sessions.value = data
    } catch (e) {
      toast(apiError(e), 'error')
    } finally {
      sessionsLoading.value = false
    }
  }

  async function openSession(id: number) {
    try {
      const { data } = await api.chatSession(id)
      messages.value = (data.messages as ChatMessageItem[]).map((m) => {
        const parsed = m.role === 'user' ? parseContextLine(m.content) : { refs: [], body: m.content }
        return {
          role: m.role,
          content: parsed.body,
          at: timeOf(m.created_at),
          contexts: parsed.refs.length ? parsed.refs : undefined,
          tools: (m.tools || []).map((t) => ({
            name: t.name,
            label: t.label || t.name,
            state: 'done' as const,
            ok: t.ok !== false,
            ms: t.ms || 0,
            summary: t.summary || '',
            args: t.args || undefined,
          })),
          reasoning: m.reasoning || undefined,
          error: m.error || undefined,
          engine: m.engine || undefined,
          seconds: m.seconds || undefined,
        }
      })
      chatId.value = id
      sessionId.value = data.agent_session_id || null
      hooks.onReset?.()
    } catch (e) {
      toast(apiError(e), 'error')
    }
  }

  async function removeSession(id: number) {
    try {
      await api.deleteChatSession(id)
      sessions.value = sessions.value.filter((s) => s.id !== id)
      if (chatId.value === id) newChat()
      toast('已删除该会话', 'success')
    } catch (e) {
      toast(apiError(e), 'error')
    }
  }

  async function loadRuntime() {
    try {
      const { data } = await api.aiConfig()
      const active = (data.sources || []).find((s: any) => s.id === data.routing?.active)
      runtime.value = {
        loaded: true,
        llmReady: !!data.llm?.api_key_set,
        model: data.llm?.model || '',
        source: active?.name || '',
      }
    } catch {
      runtime.value = { ...runtime.value, loaded: true }
    }
  }

  function dispose() {
    controller?.abort()
    stopTimer()
  }

  return reactive({
    sessions, sessionsLoading, messages, chatId, sessionId, streaming, statusText, elapsed,
    engine, mode, contexts, draft, runtime,
    setMode, setEngine, send, stop, newChat, loadSessions, openSession, removeSession, loadRuntime, dispose,
  })
}

export type AgentChat = ReturnType<typeof useAgentChat>
