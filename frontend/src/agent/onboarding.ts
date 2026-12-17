// 「开始使用」清单：四步上手，完成即打勾；可「不再显示」
import { reactive, watch } from 'vue'

export type OnboardKey = 'chat' | 'ctx' | 'write' | 'auto'

const KEY = 'aps_agent_onboard'

function restore(): { hidden: boolean; done: Record<OnboardKey, boolean> } {
  const base = { hidden: false, done: { chat: false, ctx: false, write: false, auto: false } }
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || '{}')
    return { hidden: !!saved.hidden, done: { ...base.done, ...(saved.done || {}) } }
  } catch {
    return base
  }
}

export const onboarding = reactive(restore())

watch(onboarding, (v) => localStorage.setItem(KEY, JSON.stringify(v)), { deep: true })

export function markDone(key: OnboardKey) {
  if (!onboarding.done[key]) onboarding.done[key] = true
}
