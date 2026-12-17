import { ref } from 'vue'
import { api } from '../api'
import type { Master, VersionMeta } from '../types'

// 「@ 引用上下文」的数据源：当前排产版本 + 主数据（订单 / 设备 / 人员）。
// 工作台内共享一份，模块级缓存；打开选择器时强制刷新，保证版本号是最新的。

export interface ContextData {
  version: VersionMeta | null
  orders: Master['orders']
  machines: Master['machines']
  workers: Master['workers']
}

export const contextData = ref<ContextData | null>(null)

let pending: Promise<ContextData> | null = null

export async function ensureContextData(force = false): Promise<ContextData> {
  if (contextData.value && !force) return contextData.value
  if (pending && !force) return pending
  pending = (async () => {
    try {
      const [kpi, master] = await Promise.all([api.kpi(), api.master()])
      const version = kpi.data?.version?.id ? (kpi.data.version as VersionMeta) : null
      const data: ContextData = {
        version,
        orders: master.data.orders || [],
        machines: master.data.machines || [],
        workers: master.data.workers || [],
      }
      contextData.value = data
      return data
    } finally {
      pending = null
    }
  })()
  return pending
}

/** 只刷新当前版本（每轮对话结束后调用：排产 / 报工可能产生了新版本） */
export async function refreshContextVersion(): Promise<void> {
  try {
    const { data } = await api.kpi()
    if (!contextData.value) return
    contextData.value = {
      ...contextData.value,
      version: data?.version?.id ? (data.version as VersionMeta) : null,
    }
  } catch {
    /* 版本刷新失败不影响对话 */
  }
}
