import type { Component } from 'vue';

/** 路由名（本项目用 string，不引入 elegant-router 插件） */
export type RouteKey = string;

/** 路由路径 */
export type RoutePath = string;

/** 路由名 → 路径 映射 */
export type RouteMap = Record<string, string>;

/** 末级路由名 */
export type LastLevelRouteKey = string;

/** 布局类型 */
export type RouteLayout = 'base' | 'blank';

export interface ElegantRouteMeta {
  title?: string;
  i18nKey?: string | null;
  roles?: string[];
  keepAlive?: boolean | null;
  constant?: boolean | null;
  icon?: string;
  localIcon?: string;
  iconFontSize?: number;
  order?: number | null;
  href?: string | null;
  hideInMenu?: boolean | null;
  activeMenu?: string | null;
  multiTab?: boolean | null;
  fixedIndexInTab?: number | null;
  query?: { key: string; value: string }[] | null;
  isDev?: boolean;
}

/**
 * 自定义路由定义（静态路由模式）。
 *
 * `component` 为 `'layout.base$view.dashboard'` 形式的字符串，或直接给组件。
 */
export interface ElegantConstRoute {
  name: string;
  path: string;
  component?: string | Component;
  redirect?: string;
  meta?: ElegantRouteMeta;
  props?: Record<string, unknown>;
  children?: ElegantConstRoute[];
}

export type CustomRoute = ElegantConstRoute;
