import { defineStore } from 'pinia'

export type ThemeMode = 'light' | 'dark'

export interface AccentPreset {
  name: string
  color: string
}

export const ACCENT_PRESETS: AccentPreset[] = [
  { name: '曜蓝', color: '#3b82f6' },
  { name: '霓青', color: '#22d3ee' },
  { name: '星紫', color: '#8b5cf6' },
  { name: '翡翠', color: '#34d399' },
  { name: '琥珀', color: '#fb923c' },
  { name: '玫红', color: '#f43f5e' },
]

function hexToRgb(hex: string): [number, number, number] {
  const h = hex.replace('#', '')
  const v = h.length === 3 ? h.split('').map((c) => c + c).join('') : h
  const n = parseInt(v, 16)
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255]
}

function mix(hex: string, ratio: number): string {
  const [r, g, b] = hexToRgb(hex)
  const target = ratio > 0 ? 255 : 0
  const t = Math.abs(ratio)
  const m = (c: number) => Math.round(c + (target - c) * t)
  return `#${[m(r), m(g), m(b)].map((c) => c.toString(16).padStart(2, '0')).join('')}`
}

function rgba(hex: string, a: number): string {
  const [r, g, b] = hexToRgb(hex)
  return `rgba(${r}, ${g}, ${b}, ${a})`
}

const MODE_KEY = 'aps_theme_mode'
const ACCENT_KEY = 'aps_theme_accent'

function resolveMode(): ThemeMode {
  const saved = localStorage.getItem(MODE_KEY)
  if (saved === 'light' || saved === 'dark') return saved
  return 'dark'
}

/**
 * 主题切换：优先走 View Transitions 做圆形扩散，
 * 浏览器不支持或用户关闭了动画时直接切换，不阻塞也不报错。
 */
function withTransition(origin: { x: number; y: number } | null, mutate: () => void) {
  const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
  const doc = document as Document & {
    startViewTransition?: (cb: () => void) => { ready: Promise<void>; finished: Promise<void>; skipTransition(): void }
  }
  if (!doc.startViewTransition || reduce || !origin) {
    mutate()
    return
  }
  const transition = doc.startViewTransition(mutate)
  // 兜底：过渡期间整页被 ::view-transition 伪元素覆盖，若动画卡住（如设备模拟/后台标签页）
  // 会导致整个界面无法点击。超时或失败时强制结束，保证交互始终可用。
  const guard = window.setTimeout(() => {
    try {
      transition.skipTransition()
    } catch {
      /* 过渡已结束 */
    }
  }, 900)
  transition.ready
    .then(() => {
      const endRadius = Math.hypot(
        Math.max(origin.x, window.innerWidth - origin.x),
        Math.max(origin.y, window.innerHeight - origin.y),
      )
      document.documentElement.animate(
        {
          clipPath: [
            `circle(0px at ${origin.x}px ${origin.y}px)`,
            `circle(${endRadius}px at ${origin.x}px ${origin.y}px)`,
          ],
        },
        {
          duration: 520,
          easing: 'cubic-bezier(0.16, 1, 0.3, 1)',
          pseudoElement: '::view-transition-new(root)',
        },
      )
    })
    .catch(() => {})
  transition.finished
    .catch(() => {})
    .finally(() => window.clearTimeout(guard))
}

export const useThemeStore = defineStore('theme', {
  state: () => ({
    mode: resolveMode(),
    accent: localStorage.getItem(ACCENT_KEY) || '#3b82f6',
  }),
  getters: {
    isDark: (s) => s.mode === 'dark',
  },
  actions: {
    init() {
      this.apply()
    },
    apply() {
      const root = document.documentElement
      root.dataset.theme = this.mode
      root.style.colorScheme = this.mode
      root.style.setProperty('--accent', this.accent)
      // 暗色下品牌色提亮，亮色下压深，保持对比
      root.style.setProperty('--accent-soft', this.isDark ? mix(this.accent, 0.18) : mix(this.accent, -0.16))
      root.style.setProperty('--accent-wash', rgba(this.accent, this.isDark ? 0.14 : 0.1))
      root.style.setProperty('--accent-ring', rgba(this.accent, this.isDark ? 0.26 : 0.18))
      // 广播主题变化：图表等需要手动重绘的组件据此刷新
      window.dispatchEvent(new CustomEvent('aps:theme', { detail: { mode: this.mode, accent: this.accent } }))
    },
    /** origin 为点击位置（屏幕坐标），用于圆形扩散的圆心 */
    toggleMode(origin?: { x: number; y: number } | null) {
      const next: ThemeMode = this.mode === 'dark' ? 'light' : 'dark'
      withTransition(origin ?? null, () => {
        this.mode = next
        localStorage.setItem(MODE_KEY, next)
        this.apply()
      })
    },
    setMode(mode: ThemeMode, origin?: { x: number; y: number } | null) {
      if (mode === this.mode) return
      withTransition(origin ?? null, () => {
        this.mode = mode
        localStorage.setItem(MODE_KEY, mode)
        this.apply()
      })
    },
    setAccent(color: string) {
      this.accent = color
      localStorage.setItem(ACCENT_KEY, color)
      this.apply()
    },
  },
})
