import { defineConfig, presetUno } from 'unocss'

export default defineConfig({
  presets: [presetUno()],
  theme: {
    colors: {
      bg: '#0b1220',
      panel: '#101b2d',
      card: '#131f33',
      line: '#223049',
      ink: '#e6edf7',
      muted: '#8ea3bf',
      faint: '#6c82a3',
      accent: '#4f8cff',
      accentSoft: '#3a6fe0',
      ok: '#34d399',
      warn: '#f5b544',
      bad: '#f26b6b',
      info: '#22d3ee',
    },
  },
})
