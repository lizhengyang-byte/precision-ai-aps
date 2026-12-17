import type { Component } from 'vue';

/**
 * 布局组件映射。
 *
 * `layout.base` → 带侧边栏/顶栏/页签的外壳；`layout.blank` → 无外壳（登录、403/404、数智员工工作台）。
 */
export const layouts: Record<'base' | 'blank', () => Promise<Component>> = {
  base: () => import('@/layouts/base-layout/index.vue'),
  blank: () => import('@/layouts/blank-layout/index.vue'),
};

/**
 * 视图组件映射（懒加载，供 `layout.X$view.Y` 形式的路由 component 解析）。
 *
 * 第 0 步：旧页面仍放在 `src/views/*.vue`，后续按步骤迁到 `src/views/<name>/`。
 */
export const views: Record<string, () => Promise<Component>> = {
  403: () => import('@/views/_builtin/403/index.vue'),
  404: () => import('@/views/_builtin/404/index.vue'),
  login: () => import('@/views/LoginView.vue'),
  dashboard: () => import('@/views/DashboardView.vue'),
  dispatch: () => import('@/views/DispatchView.vue'),
  kiosk: () => import('@/views/KioskView.vue'),
  ai: () => import('@/views/AiConfigView.vue'),
  admin: () => import('@/views/AdminView.vue'),
  agent: () => import('@/agent/AgentWorkbench.vue'),
};
