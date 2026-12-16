import { defineConfig, presetUno } from 'unocss'

// 颜色全部落到 CSS 变量，自动跟随亮/暗主题与主题色切换
export default defineConfig({
  presets: [presetUno()],
  theme: {
    colors: {
      bg: 'var(--bg)',
      panel: 'var(--panel)',
      card: 'var(--card)',
      line: 'var(--line)',
      ink: 'var(--ink)',
      muted: 'var(--text-3)',
      faint: 'var(--text-4)',
      accent: 'var(--accent)',
      accentSoft: 'var(--accent-soft)',
      ok: 'var(--ok)',
      warn: 'var(--warn)',
      bad: 'var(--bad)',
      info: 'var(--info)',
    },
  },
  shortcuts: {
    'flex-center': 'flex items-center justify-center',
    'text-weak': 'text-[var(--text-4)]',
  },
})
