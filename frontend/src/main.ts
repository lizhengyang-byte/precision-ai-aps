import { createApp } from 'vue';
import { setupLoading, setupNProgress } from './plugins';
import { setupStore } from './store';
import { setupRouter } from './router';
import App from './App.vue';
import 'uno.css';
import './styles/css/global.css';
import './styles.css';

async function setupApp() {
  // 启动加载屏（挂载前写入 #app，按本地主题设置预置颜色，避免闪烁）
  setupLoading();

  setupNProgress();

  const app = createApp(App);

  setupStore(app);

  await setupRouter(app);

  app.mount('#app');
}

setupApp();
