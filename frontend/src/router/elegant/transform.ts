import { defineAsyncComponent, h, type Component } from 'vue';
import type { RouteRecordRaw } from 'vue-router';
import type { ElegantConstRoute } from './types';

const LAYOUT_PREFIX = 'layout.';
const VIEW_PREFIX = 'view.';
const COMPONENT_SPLIT = '$';
const LAYOUT_NAME_SUFFIX = '_layout';

/**
 * 异步视图在加载前没有组件 name，KeepAlive 的 include 无法按路由名匹配。
 * 包一层同名组件，保证页签切换时草稿、会话和执行轨迹不会因重新挂载而丢失。
 */
function namedAsyncView(name: string, loader: () => Promise<Component>): Component {
  const AsyncView = defineAsyncComponent(loader);
  return {
    name,
    setup() {
      return () => h(AsyncView);
    },
  };
}

/**
 * 把自定义路由定义转成 vue-router 的路由表（两级结构：父 = 布局，子 = 页面）。
 *
 * - `layout.base$view.dashboard` → 父（BaseLayout，path=/dashboard）+ 子（DashboardView，path=''）
 * - `view.x` → 单级页面路由
 * - 直接给组件 → 原样作为组件路由
 */
export function transformElegantRoutesToVueRoutes(
  routes: ElegantConstRoute[],
  layouts: Record<string, () => Promise<Component>>,
  views: Record<string, () => Promise<Component>>,
): RouteRecordRaw[] {
  return routes.flatMap(route => transformElegantRouteToVueRoute(route, layouts, views));
}

export function transformElegantRouteToVueRoute(
  route: ElegantConstRoute,
  layouts: Record<string, () => Promise<Component>>,
  views: Record<string, () => Promise<Component>>,
): RouteRecordRaw[] {
  const { name, path, component, redirect, meta, props, children } = route;

  if (typeof component === 'string') {
    // 布局 + 页面：`layout.base$view.dashboard`
    if (component.startsWith(LAYOUT_PREFIX) && component.includes(COMPONENT_SPLIT)) {
      const [layoutName, viewName] = component.split(COMPONENT_SPLIT);
      const layoutComponent = layouts[layoutName.replace(LAYOUT_PREFIX, '')];
      const viewComponent = views[viewName.replace(VIEW_PREFIX, '')];

      const childRoute: RouteRecordRaw = {
        name,
        path: '',
        component: meta?.keepAlive ? namedAsyncView(name, viewComponent) : viewComponent,
        meta: (meta || {}) as RouteRecordRaw['meta'],
        props: props as RouteRecordRaw['props'],
      };

      if (children?.length) {
        childRoute.children = transformElegantRoutesToVueRoutes(children, layouts, views);
      }

      const vueLayoutRoute: RouteRecordRaw = {
        name: `${name}${LAYOUT_NAME_SUFFIX}`,
        path,
        component: layoutComponent,
        redirect,
        meta: { title: meta?.title || name },
        children: [childRoute],
      };

      return [vueLayoutRoute];
    }

    // 纯页面：`view.x`
    if (component.startsWith(VIEW_PREFIX)) {
      return [
        {
          name,
          path,
          component: views[component.replace(VIEW_PREFIX, '')],
          redirect,
          meta: (meta || {}) as RouteRecordRaw['meta'],
        },
      ];
    }
  }

  // 直接给组件（函数或对象），或纯重定向路由（无 component）
  return [
    {
      name,
      path,
      component: component as RouteRecordRaw['component'],
      redirect,
      meta: (meta || {}) as RouteRecordRaw['meta'],
    },
  ];
}
