import type { App } from 'vue';
import { createRouter, createWebHashHistory } from 'vue-router';
import { createRouterGuard } from './guard';
import { createBuiltinVueRoutes } from './routes/builtin';

/**
 * 路由历史模式固定为 hash —— FastAPI 托管静态产物，没有后端路由回退。
 */
export const router = createRouter({
  history: createWebHashHistory(),
  routes: createBuiltinVueRoutes(),
});

/** 装配路由并等待就绪 */
export async function setupRouter(app: App) {
  app.use(router);
  createRouterGuard(router);
  await router.isReady();
}
