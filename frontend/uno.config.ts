import { defineConfig, presetWind3, transformerDirectives, transformerVariantGroup } from 'unocss'
import { presetSoybeanAdmin } from './src/sa/uno-preset'
import { themeVars } from './src/theme/vars'

// 写法对齐 Soybean Admin v2.3.1 的 uno.config.ts
export default defineConfig({
  content: {
    pipeline: {
      exclude: ['node_modules', 'dist'],
    },
  },
  theme: {
    ...themeVars,
    fontSize: {
      'icon-xs': '0.875rem',
      'icon-small': '1rem',
      icon: '1.125rem',
      'icon-large': '1.5rem',
      'icon-xl': '2rem',
    },
  },
  shortcuts: {
    'card-wrapper': 'rd-8px shadow-sm',
  },
  transformers: [transformerDirectives(), transformerVariantGroup()],
  presets: [presetWind3({ dark: 'class' }), presetSoybeanAdmin()],
})
