import type { ElegantConstRoute } from '../elegant/types';
import { layouts, views } from '../elegant/imports';
import { transformElegantRoutesToVueRoutes } from '../elegant/transform';

/** 首页路径（与 VITE_ROUTE_HOME=dashboard 对应） */
export const routeHomePath = '/dashboard';

const constantRoutes: ElegantConstRoute[] = [
  {
    name: 'login',
    path: '/login',
    component: 'layout.blank$view.login',
    meta: {
      title: '登录',
      i18nKey: 'route.login',
      constant: true,
    },
  },
  {
    name: '403',
    path: '/403',
    component: 'layout.blank$view.403',
    meta: {
      title: '无权限',
      i18nKey: 'route.403',
      constant: true,
    },
  },
  {
    name: '404',
    path: '/404',
    component: 'layout.blank$view.404',
    meta: {
      title: '页面不存在',
      i18nKey: 'route.404',
      constant: true,
    },
  },
];

const authRoutes: ElegantConstRoute[] = [
  {
    name: 'dashboard',
    path: '/dashboard',
    component: 'layout.base$view.dashboard',
    meta: {
      title: '排产看板',
      i18nKey: 'route.dashboard',
      icon: 'mdi:view-dashboard-outline',
      order: 1,
      keepAlive: true,
    },
  },
  {
    name: 'dispatch',
    path: '/dispatch',
    component: 'layout.base$view.dispatch',
    meta: {
      title: '派工 · OEE',
      i18nKey: 'route.dispatch',
      icon: 'mdi:clipboard-text-outline',
      order: 2,
      keepAlive: true,
    },
  },
  {
    name: 'kiosk',
    path: '/kiosk',
    component: 'layout.base$view.kiosk',
    meta: {
      title: '车间电子屏',
      i18nKey: 'route.kiosk',
      icon: 'mdi:monitor-dashboard',
      order: 3,
    },
  },
  {
    name: 'agent',
    path: '/agent',
    component: 'layout.base$view.agent',
    meta: {
      title: '数智员工',
      i18nKey: 'route.agent',
      icon: 'mdi:robot-outline',
      roles: ['admin', 'planner'],
      order: 4,
      keepAlive: true,
      fullPage: true,
    },
  },
  {
    name: 'ai',
    path: '/ai',
    component: 'layout.base$view.ai',
    meta: {
      title: 'AI 配置',
      i18nKey: 'route.ai',
      icon: 'mdi:cog-outline',
      roles: ['admin'],
      order: 5,
    },
  },
  {
    name: 'admin',
    path: '/admin',
    component: 'layout.base$view.admin',
    meta: {
      title: '账号与审批',
      i18nKey: 'route.admin',
      icon: 'mdi:shield-account-outline',
      roles: ['admin', 'planner'],
      order: 6,
    },
  },
];

/** 创建静态路由（constant + auth 两类） */
export function createStaticRoutes() {
  return {
    constantRoutes,
    authRoutes,
  };
}

/** 把自定义路由定义转成 vue-router 路由表 */
export function getAuthVueRoutes(routes: ElegantConstRoute[]) {
  return transformElegantRoutesToVueRoutes(routes, layouts, views);
}
