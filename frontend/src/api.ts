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
  testAiConfig: (message?: string) => http.post('/api/ai/config/test', { message }),
  agentTools: () => http.get('/api/ai/tools'),
  agentRun: (message: string, history: any[] = []) => http.post('/api/ai/run', { message, history }),
  agentChat: (message: string, sessionId: string | null = null) =>
    http.post('/api/ai/agent/chat', { message, session_id: sessionId }, { timeout: 300000 }),
  agentOpencodeExport: () => http.post('/api/ai/opencode/export'),
}
