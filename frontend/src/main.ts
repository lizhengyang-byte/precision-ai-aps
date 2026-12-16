import { createApp } from 'vue'
import { createPinia } from 'pinia'
import 'uno.css'
import './styles.css'
import App from './App.vue'
import { router } from './router'
import { useThemeStore } from './stores/theme'

const app = createApp(App)
const pinia = createPinia()
app.use(pinia)
app.use(router)

// 挂载前应用主题（亮/暗 + 主色），避免闪烁
useThemeStore(pinia).init()

app.mount('#app')
