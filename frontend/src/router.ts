import { createRouter, createWebHashHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { useAuthStore } from './stores/auth'

// 菜单/页签共用的单一事实源：name 即路由名，meta 携带标题与图标
export interface MenuRoute {
  name: string
  title: string
  icon: string
  roles?: string[]
}

export const MENU_ROUTES: MenuRoute[] = [
  { name: 'dashboard', title: '排产看板', icon: 'dashboard' },
  { name: 'dispatch', title: '派工 · OEE', icon: 'dispatch' },
  { name: 'kiosk', title: '车间电子屏', icon: 'kiosk' },
  { name: 'ai', title: 'AI 数智员工', icon: 'ai', roles: ['admin'] },
  { name: 'admin', title: '账号与审批', icon: 'admin', roles: ['admin', 'planner'] },
]

const routes: RouteRecordRaw[] = [
  { path: '/login', name: 'login', component: () => import('./views/LoginView.vue'), meta: { title: '登录' } },
  {
    path: '/',
    component: () => import('./layouts/BasicLayout.vue'),
    redirect: { name: 'dashboard' },
    children: [
      { path: '', name: 'dashboard', component: () => import('./views/DashboardView.vue'), meta: { title: '排产看板', icon: 'dashboard', requiresAuth: true } },
      { path: 'dispatch', name: 'dispatch', component: () => import('./views/DispatchView.vue'), meta: { title: '派工 · OEE', icon: 'dispatch', requiresAuth: true } },
      { path: 'kiosk', name: 'kiosk', component: () => import('./views/KioskView.vue'), meta: { title: '车间电子屏', icon: 'kiosk', requiresAuth: true } },
      { path: 'ai', name: 'ai', component: () => import('./views/AiConfigView.vue'), meta: { title: 'AI 数智员工', icon: 'ai', requiresAuth: true, roles: ['admin'] } },
      { path: 'admin', name: 'admin', component: () => import('./views/AdminView.vue'), meta: { title: '账号与审批', icon: 'admin', requiresAuth: true, roles: ['admin', 'planner'] } },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

export const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuthed) return { name: 'login' }
  if (to.meta.roles && auth.user && !(to.meta.roles as string[]).includes(auth.role)) return { name: 'dashboard' }
  return true
})
