import { createRouter, createWebHashHistory } from 'vue-router'
import { useAuthStore } from './stores/auth'

export const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/login', name: 'login', component: () => import('./views/LoginView.vue') },
    { path: '/', name: 'dashboard', component: () => import('./views/DashboardView.vue'), meta: { requiresAuth: true } },
    { path: '/dispatch', name: 'dispatch', component: () => import('./views/DispatchView.vue'), meta: { requiresAuth: true } },
    { path: '/kiosk', name: 'kiosk', component: () => import('./views/KioskView.vue'), meta: { requiresAuth: true } },
    { path: '/admin', name: 'admin', component: () => import('./views/AdminView.vue'), meta: { requiresAuth: true, roles: ['admin', 'planner'] } },
    { path: '/ai', name: 'ai', component: () => import('./views/AiConfigView.vue'), meta: { requiresAuth: true, roles: ['admin'] } },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuthed) return { name: 'login' }
  if (to.meta.roles && auth.user && !(to.meta.roles as string[]).includes(auth.role)) return { name: 'dashboard' }
  return true
})
