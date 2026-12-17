/**
 * 全局消息提示：统一转调 Naive UI 的 window.$message（由 AppProvider 注入）。
 */
export function toast(message: string, type: 'info' | 'success' | 'error' = 'info') {
  const api = window.$message
  if (!api) {
    console.warn('[toast] window.$message 未就绪：', message)
    return
  }
  if (type === 'success') api.success(message)
  else if (type === 'error') api.error(message)
  else api.info(message)
}
