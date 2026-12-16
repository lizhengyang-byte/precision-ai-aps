import { reactive } from 'vue'

export interface ToastItem {
  id: number
  message: string
  type: 'info' | 'success' | 'error'
  /** 剩余寿命（毫秒），用于进度条动画 */
  ttl: number
}

const TTL = 3600
let seq = 0
export const toasts = reactive<ToastItem[]>([])

export function toast(message: string, type: ToastItem['type'] = 'info') {
  const id = ++seq
  toasts.push({ id, message, type, ttl: TTL })
  setTimeout(() => dismiss(id), TTL)
}

export function dismiss(id: number) {
  const i = toasts.findIndex((t) => t.id === id)
  if (i >= 0) toasts.splice(i, 1)
}
