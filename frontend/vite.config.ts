import { fileURLToPath, URL } from 'node:url'
import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import UnoCSS from 'unocss/vite'
import { NaiveUiResolver } from 'unplugin-vue-components/resolvers'
import Components from 'unplugin-vue-components/vite'
import IconsResolver from 'unplugin-icons/resolver'
import Icons from 'unplugin-icons/vite'

// 构建时间：主题设置用它在发版后自动覆盖用户本地的旧设置（见 store/modules/theme/shared.ts）
function getBuildTime() {
  const fmt = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'Asia/Shanghai',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  })
  return fmt.format(new Date())
}

// 开发时 base 为 '/'，生产构建时落到 FastAPI 的 /static/ 之下
export default defineConfig(({ command, mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  return {
  base: command === 'build' ? '/static/' : '/',
  plugins: [
    vue(),
    UnoCSS(),
    // 图标全部编译期内联，车间断网也能正常显示
    Icons({ compiler: 'vue3', scale: 1, defaultClass: 'inline-block' }),
    Components({
      dts: 'src/typings/components.d.ts',
      types: [{ from: 'vue-router', names: ['RouterLink', 'RouterView'] }],
      resolvers: [
        NaiveUiResolver(),
        IconsResolver({ componentPrefix: env.VITE_ICON_PREFIX || 'icon' }),
      ],
    }),
  ],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  define: {
    BUILD_TIME: JSON.stringify(getBuildTime()),
  },
  build: {
    outDir: '../app/static',
    emptyOutDir: true,
    reportCompressedSize: false,
    commonjsOptions: {
      ignoreTryCatch: false,
    },
  },
  server: {
    port: 5173,
    proxy: { '/api': 'http://localhost:8000' },
  },
  }
})
