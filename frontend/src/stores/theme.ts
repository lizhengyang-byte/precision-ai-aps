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
      root.style.setProperty('--accent-wash', rgba(this.accent, 0.14))
      root.style.setProperty('--accent-ring', rgba(this.accent, 0.24))
    },
    toggleMode() {
      this.mode = this.mode === 'dark' ? 'light' : 'dark'
      localStorage.setItem(MODE_KEY, this.mode)
      this.apply()
    },
    setMode(mode: ThemeMode) {
      this.mode = mode
      localStorage.setItem(MODE_KEY, mode)
      this.apply()
    },
    setAccent(color: string) {
      this.accent = color
      localStorage.setItem(ACCENT_KEY, color)
      this.apply()
    },
  },
})
