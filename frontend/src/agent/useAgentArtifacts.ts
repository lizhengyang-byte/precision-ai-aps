// 产出面板：工具跑完后按需拉现有接口，把结果渲染成结构化卡片。
// 恢复历史会话时从消息里的工具记录重新推导卡片种类（数据是当前实时值，不是当时快照）。

import { reactive, ref } from 'vue'
import { api, apiError } from '../api'
import type { Msg } from './useAgentChat'

export type CardKey =
  | 'kpi' | 'warnings' | 'radar' | 'capacity' | 'oee' | 'dispatch' | 'feasibility' | 'advice'

export interface ArtifactCard {
  key: CardKey
  title: string
  icon: string
  loading: boolean
  error: string
  data: any
  updatedAt: string
}

interface CardSpec {
  title: string
  icon: string
  endpoint: string
  load: () => Promise<{ data: any }>
}

const SPECS: Record<CardKey, CardSpec> = {
  kpi: { title: '排产 KPI', icon: 'chart', endpoint: '/api/kpi', load: () => api.kpi() },
  warnings: { title: '三级预警', icon: 'alert', endpoint: '/api/warnings', load: () => api.warnings() },
  radar: { title: '风险雷达', icon: 'activity', endpoint: '/api/ai/radar', load: () => api.radar() },
  capacity: { title: '产能负荷', icon: 'gauge', endpoint: '/api/capacity', load: () => api.capacity(7) },
  oee: { title: '设备 OEE', icon: 'target', endpoint: '/api/oee', load: () => api.oee() },
  dispatch: { title: '今日派工', icon: 'clipboard', endpoint: '/api/dispatch', load: () => api.dispatch() },
  feasibility: { title: '交期可行性', icon: 'checkCircle', endpoint: '/api/feasibility', load: () => api.feasibility() },
  advice: { title: '策略推荐', icon: 'sparkles', endpoint: '/api/ai/advice', load: () => api.advice() },
}

// 工具 → 卡片。写工具（排产 / 报工 / 登记异常）完成后刷新 KPI
const CARD_BY_TOOL: Record<string, CardKey> = {
  solve_schedule: 'kpi',
  get_kpi: 'kpi',
  get_current_schedule: 'kpi',
  report_progress: 'kpi',
  register_event: 'kpi',
  get_warnings: 'warnings',
  get_risk_radar: 'radar',
  get_capacity: 'capacity',
  get_oee: 'oee',
  get_dispatch: 'dispatch',
  get_feasibility: 'feasibility',
  get_strategy_advice: 'advice',
}

export const cardKeyOfTool = (name: string): CardKey | undefined => CARD_BY_TOOL[name]

export type AgentArtifacts = ReturnType<typeof useAgentArtifacts>

export function useAgentArtifacts() {
  const cards = ref<ArtifactCard[]>([])

  function blank(key: CardKey): ArtifactCard {
    const spec = SPECS[key]
    return { key, title: spec.title, icon: spec.icon, loading: false, error: '', data: null, updatedAt: '' }
  }

  async function refresh(card: ArtifactCard) {
    // 必须经 cards.value 取到响应式代理再改：activate 刚 push 进来的是原始对象，
    // 直接改它不会触发重渲染，卡片会停在骨架屏。
    const target = cards.value.find((c) => c.key === card.key) ?? card
    target.loading = true
    target.error = ''
    try {
      const { data } = await SPECS[target.key].load()
      target.data = data
      target.updatedAt = new Date().toLocaleTimeString('zh-CN', { hour12: false })
    } catch (e) {
      target.error = apiError(e)
    } finally {
      target.loading = false
    }
  }

  /** 激活一张卡片（已存在则刷新） */
  function activate(key: CardKey) {
    const card = cards.value.find((c) => c.key === key)
    if (card) return refresh(card)
    const fresh = blank(key)
    cards.value.push(fresh)
    return refresh(fresh)
  }

  /** 工具完成：成功才拉数据 */
  function onToolDone(name: string, ok: boolean) {
    const key = CARD_BY_TOOL[name]
    if (key && ok) void activate(key)
  }

  /** 从整段对话推导卡片（新建会话清空，打开历史按记录恢复） */
  function deriveFrom(messages: Msg[]) {
    cards.value = []
    const seen = new Set<CardKey>()
    for (const m of messages) {
      for (const t of m.tools || []) {
        const key = CARD_BY_TOOL[t.name]
        if (key && t.ok && !seen.has(key)) {
          seen.add(key)
          void activate(key)
        }
      }
    }
  }

  function dismiss(key: CardKey) {
    cards.value = cards.value.filter((c) => c.key !== key)
  }

  return reactive({ cards, activate, refresh, onToolDone, deriveFrom, dismiss })
}
