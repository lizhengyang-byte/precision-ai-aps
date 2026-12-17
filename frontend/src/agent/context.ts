// @ 引用上下文：把选中的「版本 / 订单 / 设备 / 人员」拼成一行前缀，随消息一起发给模型。
// 前缀就是消息正文的一部分，原样落库，多轮都能看到；恢复历史时再拆回芯片。

export type ContextKind = 'version' | 'order' | 'machine' | 'worker'

export interface ContextRef {
  kind: ContextKind
  id: string
  label: string
  detail?: string
}

const PREFIX = '> 上下文：'
const KIND_LABEL: Record<ContextKind, string> = {
  version: '当前版本',
  order: '订单',
  machine: '设备',
  worker: '人员',
}
const LABEL_TO_KIND = Object.fromEntries(
  Object.entries(KIND_LABEL).map(([k, v]) => [v, k]),
) as Record<string, ContextKind>

export const refKey = (r: ContextRef) => `${r.kind}:${r.id}`

export const contextIcon = (kind: ContextKind) =>
  ({ version: 'layers', order: 'package', machine: 'factory', worker: 'user' })[kind]

export function buildContextLine(refs: ContextRef[]): string {
  if (!refs.length) return ''
  const parts = refs.map((r) => {
    const head = `${KIND_LABEL[r.kind]} ${r.label}`.trim()
    return r.detail ? `${head}（${r.detail}）` : head
  })
  return `${PREFIX}${parts.join('；')}\n`
}

export function parseContextLine(text: string): { refs: ContextRef[]; body: string } {
  const src = text || ''
  if (!src.startsWith(PREFIX)) return { refs: [], body: src }
  const nl = src.indexOf('\n')
  const line = nl < 0 ? src : src.slice(0, nl)
  const body = nl < 0 ? '' : src.slice(nl + 1)
  const refs: ContextRef[] = []
  for (const part of line.slice(PREFIX.length).split('；')) {
    const m = part.trim().match(/^(当前版本|订单|设备|人员)\s*(.*?)(?:（(.*)）)?$/)
    if (!m) continue
    const kind = LABEL_TO_KIND[m[1]]
    const label = (m[2] || '').trim()
    refs.push({ kind, id: kind === 'version' ? label.replace(/^#/, '') : label, label, detail: m[3] || undefined })
  }
  return { refs, body }
}
