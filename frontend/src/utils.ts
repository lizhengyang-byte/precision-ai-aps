export const pct = (v: number | null | undefined) => `${Math.round((v || 0) * 100)}%`

export const num = (v: number | null | undefined, d = 0) => Number(v || 0).toFixed(d)

export function fmt(iso: string | null | undefined): string {
  if (!iso) return '-'
  const d = new Date(iso)
  if (Number.isNaN(+d)) return iso
  const p = (n: number) => String(n).padStart(2, '0')
  return `${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}

export function fmtDate(iso: string | null | undefined): string {
  if (!iso) return '-'
  const d = new Date(iso)
  if (Number.isNaN(+d)) return iso
  const p = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`
}

export const shortTime = (iso: string | null | undefined) => fmt(iso)?.slice(5)

export const esc = (s: unknown) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]!))

export const LEVEL_ORDER: Record<string, number> = { 高: 0, 中: 1, 低: 2 }
