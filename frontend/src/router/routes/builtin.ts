import type { CustomRoute } from '../elegant/types';
import { layouts, views } from '../elegant/imports';
import { transformElegantRoutesToVueRoutes } from '../elegant/transform';

/**
 * 根路由：重定向到首页。
 *
 * 首页固定为排产看板（VITE_ROUTE_HOME=dashboard），其路径为 `/dashboard`（见 routes/index.ts）。
 */
export const ROOT_ROUTE: CustomRoute = {
  name: 'root',
  path: '/',
  redirect: '/dashboard',
  meta: {
    title: 'root',
    constant: true,
  },
};

const NOT_FOUND_ROUTE: CustomRoute = {
  name: 'not-found',
  path: '/:pathMatch(.*)*',
  component: 'layout.blank$view.404',
  meta: {
    title: 'not-found',
    constant: true,
  },
};

/** 内置路由：必须在 vue-router 创建时注册 */
const builtinRoutes: CustomRoute[] = [ROOT_ROUTE, NOT_FOUND_ROUTE];

/** 创建内置 vue 路由 */
export function createBuiltinVueRoutes() {
  return transformElegantRoutesToVueRoutes(builtinRoutes, layouts, views);
}
