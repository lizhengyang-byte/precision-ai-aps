import type { RouteMap } from './types';
import { createStaticRoutes } from '@/router/routes';

/**
 * 静态「路由名 → 路径」映射，等价于官方 @elegant-router/vue 在编译期生成的 routeMap。
 *
 * 用静态路由定义推导，而不是运行时 router.getRoutes()：这样在路由尚未注册前
 * （如 initHomeTab 首次调用时）也能拿到正确路径。
 */
function buildRouteMap(): RouteMap {
  const map: RouteMap = {
    root: '/',
    'not-found': '/:pathMatch(.*)*',
  };

  const { constantRoutes, authRoutes } = createStaticRoutes();

  const collect = (routes: typeof constantRoutes) => {
    routes.forEach(route => {
      map[route.name] = route.path;
      route.children?.forEach(collect);
    });
  };

  collect([...constantRoutes, ...authRoutes]);

  return map;
}

let routeMap: RouteMap | null = null;

export function getRoutePath(key: string): string {
  if (!routeMap) {
    routeMap = buildRouteMap();
  }
  return routeMap[key] || '';
}

export function getRouteName(path: string): string {
  if (!routeMap) {
    routeMap = buildRouteMap();
  }
  return Object.keys(routeMap).find(key => routeMap[key] === path) || '';
}
