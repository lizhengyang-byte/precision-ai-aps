import axios from 'axios'
import type { AxiosError } from 'axios'

const TOKEN_KEY = 'aps_token'

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY) || '',
  set: (t: string) => localStorage.setItem(TOKEN_KEY, t),
  clear: () => localStorage.removeItem(TOKEN_KEY),
}

export const http = axios.create({ baseURL: '', timeout: 60000 })

http.interceptors.request.use((cfg) => {
  const t = tokenStore.get()
  if (t) cfg.headers.Authorization = `Bearer ${t}`
  return cfg
})

http.interceptors.response.use(
  (res) => res,
  (err: AxiosError) => {
    const url = err.config?.url || ''
    if (err.response?.status === 401 && !url.includes('/auth/login')) {
      tokenStore.clear()
      if (!location.hash.includes('/login')) location.hash = '#/login'
    }
    return Promise.reject(err)
  },
)

export function apiError(e: unknown): string {
  const err = e as AxiosError<{ detail?: string }>
  return err.response?.data?.detail || err.message || '请求失败'
}

// ---- 类型化接口 ----

export const api = {
  login: (username: string, password: string) =>
    http.post('/api/auth/login', { username, password }),
  me: () => http.get('/api/auth/me'),
  changePassword: (old_password: string, new_password: string) =>
    http.post('/api/auth/change-password', { old_password, new_password }),

  master: () => http.get('/api/master'),
  current: () => http.get('/api/schedule/current'),
  versions: () => http.get('/api/schedule/versions'),
  diff: (base: number, target: number) => http.get('/api/schedule/diff', { params: { base, target } }),
  solve: (strategy: string, time_limit = 8, note = '看板手动排产', freeze = true) =>
    http.post('/api/schedule/solve', { strategy, time_limit, note, freeze }),

  advice: () => http.get('/api/ai/advice'),
  radar: () => http.get('/api/ai/radar'),
  chat: (message: string, execute = true) => http.post('/api/ai/chat', { message, execute }),

  feasibility: () => http.get('/api/feasibility'),
  warnings: () => http.get('/api/warnings'),

  report: (assignment_id: number, good_qty: number, scrap_qty: number, extra?: Record<string, any>) =>
    http.post('/api/progress/report', { assignment_id, good_qty, scrap_qty, ...(extra || {}) }),
  events: (kind: string, payload: Record<string, any>, message = '', duration_minutes?: number) =>
    http.post('/api/events', { kind, payload, message, duration_minutes }),

  planState: () => http.get('/api/plan/state'),
  planTransition: (version_id: number, action: string, note = '') =>
    http.post(`/api/plan/${version_id}/${action}`, { note }),

  dispatch: (day?: string) => http.get('/api/dispatch', { params: day ? { day } : {} }),
  oee: () => http.get('/api/oee'),
  capacity: (days = 7) => http.get('/api/capacity', { params: { days } }),

  users: () => http.get('/api/users'),
  createUser: (username: string, password: string, full_name: string, role: string) =>
    http.post('/api/users', { username, password, full_name, role }),
  audits: (limit = 50) => http.get('/api/audits', { params: { limit } }),

  aiConfig: () => http.get('/api/ai/config'),
  saveAiConfig: (cfg: Record<string, any>) => http.put('/api/ai/config', cfg),
  testAiConfig: (payload: Record<string, any> = {}) => http.post('/api/ai/config/test', payload),
  activateSource: (id: string) => http.post(`/api/ai/sources/${id}/activate`),
  agentTools: () => http.get('/api/ai/tools'),
  agentRun: (message: string, history: any[] = []) => http.post('/api/ai/run', { message, history }),
  agentChat: (message: string, sessionId: string | null = null) =>
    http.post('/api/ai/agent/chat', { message, session_id: sessionId }, { timeout: 300000 }),
  agentOpencodeExport: () => http.post('/api/ai/opencode/export'),

  chatSessions: () => http.get('/api/ai/chat/sessions'),
  chatSession: (id: number) => http.get(`/api/ai/chat/sessions/${id}`),
  deleteChatSession: (id: number) => http.delete(`/api/ai/chat/sessions/${id}`),

  kpi: () => http.get('/api/kpi'),

  automationKinds: () => http.get('/api/ai/automations/kinds'),
  automations: () => http.get('/api/ai/automations'),
  createAutomation: (payload: Record<string, any>) => http.post('/api/ai/automations', payload),
  updateAutomation: (id: number, payload: Record<string, any>) => http.patch(`/api/ai/automations/${id}`, payload),
  deleteAutomation: (id: number) => http.delete(`/api/ai/automations/${id}`),
  runAutomation: (id: number) => http.post(`/api/ai/automations/${id}/run`),
  automationRuns: (id: number, limit = 20) => http.get(`/api/ai/automations/${id}/runs`, { params: { limit } }),

  skills: () => http.get('/api/ai/skills'),
  createSkill: (payload: Record<string, any>) => http.post('/api/ai/skills', payload),
  importSkill: (payload: Record<string, any>) => http.post('/api/ai/skills/import', payload),
  updateSkill: (id: number, payload: Record<string, any>) => http.patch(`/api/ai/skills/${id}`, payload),
  deleteSkill: (id: number) => http.delete(`/api/ai/skills/${id}`),
}

// ---- 数智员工流式对话（SSE） ----

export interface AgentEvent {
  type: 'start' | 'session' | 'status' | 'reasoning' | 'delta' | 'tool' | 'error' | 'done'
  [key: string]: any
}

export interface AgentStreamOptions {
  sessionId?: string | null
  chatId?: number | null
  history?: Array<{ role: string; content: string }>
  engine?: string
  /** 权限模式：read 只读（不给模型写工具）/ write 可执行 */
  mode?: 'read' | 'write'
  signal?: AbortSignal
  onEvent: (event: AgentEvent) => void
}

/**
 * 调用 POST /api/ai/agent/chat/stream 并逐条消费 SSE 事件。
 * 事件协议见 app/agent/events.py：start / status / reasoning / delta / tool / error / done。
 */
export async function agentChatStream(message: string, opts: AgentStreamOptions): Promise<void> {
  const token = tokenStore.get()
  const res = await fetch('/api/ai/agent/chat/stream', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify({
      message,
      session_id: opts.sessionId ?? null,
      chat_id: opts.chatId ?? null,
      history: opts.history ?? [],
      engine: opts.engine ?? 'auto',
      mode: opts.mode ?? 'write',
    }),
    signal: opts.signal,
  })

  if (res.status === 401) {
    tokenStore.clear()
    if (!location.hash.includes('/login')) location.hash = '#/login'
  }
  if (!res.ok || !res.body) {
    let detail = `请求失败（${res.status}）`
    try {
      const data = await res.json()
      if (data?.detail) detail = String(data.detail)
    } catch {
      /* 非 JSON 响应，保留默认文案 */
    }
    throw new Error(detail)
  }

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  for (;;) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    let idx: number
    while ((idx = buffer.indexOf('\n\n')) >= 0) {
      const frame = buffer.slice(0, idx)
      buffer = buffer.slice(idx + 2)
      for (const line of frame.split('\n')) {
        if (!line.startsWith('data:')) continue
        const raw = line.slice(5).trim()
        if (!raw) continue
        try {
          opts.onEvent(JSON.parse(raw) as AgentEvent)
        } catch {
          /* 忽略半截/非法帧 */
        }
      }
    }
  }
}
