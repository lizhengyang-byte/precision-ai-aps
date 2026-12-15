<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'
import { useDataStore } from './stores/data'
import { toasts } from './toast'
import ChatSidebar from './components/ChatSidebar.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const data = useDataStore()

const menuOpen = ref(false)

const isLogin = computed(() => route.name === 'login')

const nav = computed(() => {
  const items = [
    { name: 'dashboard', label: '排产看板', icon: 'grid' },
    { name: 'dispatch', label: '派工 · OEE', icon: 'clipboard' },
    { name: 'kiosk', label: '车间电子屏', icon: 'screen' },
  ]
  if (auth.isAdmin) items.push({ name: 'ai', label: 'AI 数智员工', icon: 'cpu' })
  if (auth.canPlan) items.push({ name: 'admin', label: '账号与审批', icon: 'shield' })
  return items
})

const titles: Record<string, string> = {
  dashboard: '排产看板',
  dispatch: '派工 · OEE',
  kiosk: '车间电子屏',
  admin: '账号与审批',
  ai: 'AI 数智员工',
}

function go(name: string) {
  menuOpen.value = false
  router.push({ name })
}

function logout() {
  auth.logout()
  router.push({ name: 'login' })
}

onMounted(() => {
  if (auth.isAuthed) data.refreshPlanStatus().catch(() => {})
})

const planPill = computed(() => {
  const map: Record<string, { label: string; cls: string }> = {
    ok: { label: '草稿', cls: 'mute' },
    submitted: { label: '待审批', cls: 'warn' },
    approved: { label: '已审批', cls: 'info' },
    rejected: { label: '已驳回', cls: 'bad' },
    published: { label: '已发布', cls: 'ok' },
    archived: { label: '已归档', cls: 'mute' },
  }
  return map[data.planStatus] || { label: data.planStatus, cls: 'mute' }
})
</script>

<template>
  <div v-if="isLogin" class="login-root">
    <router-view />
  </div>

  <div v-else class="shell">
    <aside class="sidebar" :class="{ open: menuOpen }">
      <div class="brand">
        <div class="brand-mark">APS</div>
        <div class="brand-text">
          <strong>精密加工排产</strong>
          <span>智能排产与进度管控</span>
        </div>
      </div>

      <nav class="nav">
        <button
          v-for="item in nav"
          :key="item.name"
          class="nav-item"
          :class="{ active: route.name === item.name }"
          @click="go(item.name)"
        >
          <svg viewBox="0 0 24 24" class="nav-ico" aria-hidden="true">
            <g v-if="item.icon === 'grid'" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3.5" y="3.5" width="7" height="7" rx="1.5" /><rect x="13.5" y="3.5" width="7" height="7" rx="1.5" />
              <rect x="3.5" y="13.5" width="7" height="7" rx="1.5" /><rect x="13.5" y="13.5" width="7" height="7" rx="1.5" />
            </g>
            <g v-else-if="item.icon === 'clipboard'" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
              <rect x="5" y="4" width="14" height="17" rx="2" /><path d="M9 4V3a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v1" /><path d="M9 9h6M9 13h6M9 17h3" />
            </g>
            <g v-else-if="item.icon === 'screen'" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3" y="4.5" width="18" height="12" rx="2" /><path d="M8 20h8M12 16.5V20" />
            </g>
            <g v-else-if="item.icon === 'cpu'" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
              <rect x="6.5" y="6.5" width="11" height="11" rx="2" /><rect x="10" y="10" width="4" height="4" />
              <path d="M12 3.5v3M12 17.5v3M3.5 12h3M17.5 12h3M8.5 3.5v1.5M15.5 3.5v1.5M8.5 19v1.5M15.5 19v1.5" />
            </g>
            <g v-else fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 3l7 3v5c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z" /><path d="M9.5 12l1.8 1.8 3.4-3.6" />
            </g>
          </svg>
          <span>{{ item.label }}</span>
        </button>
      </nav>

      <div class="side-foot">
        <div class="side-user">
          <div class="avatar">{{ auth.displayName.slice(0, 1) }}</div>
          <div class="side-user-meta">
            <strong>{{ auth.displayName }}</strong>
            <span>{{ auth.role }}</span>
          </div>
          <button class="logout" title="退出登录" @click="logout">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
              <path d="M9 21H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3M16 17l5-5-5-5M21 12H9" />
            </svg>
          </button>
        </div>
      </div>
    </aside>

    <div class="stage">
      <header class="topbar">
        <div class="topbar-left">
          <button class="burger" @click="menuOpen = !menuOpen" aria-label="菜单">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16" /></svg>
          </button>
          <h1 class="page-title">{{ titles[route.name as string] || '排产看板' }}</h1>
        </div>
        <div class="topbar-right">
          <span class="pill" :class="planPill.cls">{{ planPill.label }}</span>
          <span class="top-sep"></span>
          <span class="top-user">{{ auth.displayName }}</span>
        </div>
      </header>

      <main class="content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>

    <!-- 数智员工对话侧边栏（可开合；kiosk 电子屏下自动隐藏） -->
    <ChatSidebar />

    <!-- 全局 Toast -->
    <div class="toasts">
      <transition-group name="slide">
        <div v-for="t in toasts" :key="t.id" class="toast" :class="t.type">{{ t.message }}</div>
      </transition-group>
    </div>

    <div v-if="menuOpen" class="scrim" @click="menuOpen = false"></div>
  </div>
</template>

<style scoped>
.shell { display: flex; height: 100%; overflow: hidden; }

.sidebar {
  width: 224px; flex: none; display: flex; flex-direction: column;
  background: linear-gradient(180deg, #0f1a2c, #0b1424);
  border-right: 1px solid var(--line);
}
.brand { display: flex; align-items: center; gap: 11px; padding: 20px 18px 18px; }
.brand-mark {
  width: 38px; height: 38px; border-radius: 11px; display: grid; place-items: center;
  font-weight: 700; font-size: 13px; letter-spacing: 0.5px; color: #fff;
  background: linear-gradient(135deg, #5a97ff, #3a6fe0); box-shadow: 0 6px 18px rgba(79, 140, 255, 0.35);
}
.brand-text { display: flex; flex-direction: column; line-height: 1.3; }
.brand-text strong { font-size: 14px; font-weight: 650; letter-spacing: 0.3px; }
.brand-text span { font-size: 10px; color: var(--faint); }

.nav { flex: 1; padding: 8px 10px; display: flex; flex-direction: column; gap: 4px; }
.nav-item {
  display: flex; align-items: center; gap: 11px; width: 100%; text-align: left;
  padding: 10px 12px; border: 1px solid transparent; border-radius: 10px;
  background: transparent; color: var(--muted); font: inherit; font-size: 13px; cursor: pointer;
  transition: all 0.15s ease;
}
.nav-item:hover { color: var(--ink); background: rgba(79, 140, 255, 0.07); }
.nav-item.active { color: #eaf2ff; background: rgba(79, 140, 255, 0.14); border-color: rgba(79, 140, 255, 0.28); font-weight: 600; }
.nav-ico { width: 18px; height: 18px; flex: none; }

.side-foot { padding: 14px; border-top: 1px solid var(--line-soft); }
.side-user { display: flex; align-items: center; gap: 10px; }
.avatar {
  width: 34px; height: 34px; border-radius: 50%; flex: none; display: grid; place-items: center;
  font-weight: 650; color: #fff; background: linear-gradient(135deg, #22d3ee, #4f8cff);
}
.side-user-meta { display: flex; flex-direction: column; line-height: 1.3; min-width: 0; flex: 1; }
.side-user-meta strong { font-size: 12px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.side-user-meta span { font-size: 10px; color: var(--faint); }
.logout { width: 32px; height: 32px; border-radius: 8px; border: 1px solid var(--line); background: transparent; color: var(--muted); cursor: pointer; display: grid; place-items: center; transition: all 0.15s ease; }
.logout:hover { color: var(--bad); border-color: rgba(242, 107, 107, 0.4); }
.logout svg { width: 15px; height: 15px; }

.stage { flex: 1; display: flex; flex-direction: column; min-width: 0; }
.topbar {
  height: 60px; flex: none; display: flex; align-items: center; justify-content: space-between;
  padding: 0 22px; border-bottom: 1px solid var(--line);
  background: linear-gradient(180deg, rgba(19, 31, 51, 0.8), rgba(11, 18, 32, 0.4));
  backdrop-filter: blur(8px);
}
.topbar-left { display: flex; align-items: center; gap: 14px; }
.burger { display: none; width: 36px; height: 36px; border-radius: 9px; border: 1px solid var(--line); background: transparent; color: var(--muted); cursor: pointer; }
.burger svg { width: 18px; height: 18px; }
.page-title { margin: 0; font-size: 16px; font-weight: 600; letter-spacing: 0.3px; }
.topbar-right { display: flex; align-items: center; gap: 12px; }
.top-sep { width: 1px; height: 20px; background: var(--line); }
.top-user { color: var(--muted); font-size: 12px; }

.content { flex: 1; overflow-y: auto; padding: 20px 22px 40px; }

.toasts { position: fixed; right: 24px; bottom: 24px; z-index: 100; display: flex; flex-direction: column; gap: 10px; }
.toast {
  background: #16233a; border: 1px solid #2b3d5c; border-left: 3px solid var(--accent);
  border-radius: 10px; padding: 11px 15px; font-size: 12px; color: #dbe7f7;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45); max-width: 400px;
}
.toast.success { border-left-color: var(--ok); }
.toast.error { border-left-color: var(--bad); }

.scrim { display: none; }

@media (max-width: 900px) {
  .sidebar {
    position: fixed; inset: 0 auto 0 0; z-index: 40; transform: translateX(-100%);
    transition: transform 0.22s ease;
  }
  .sidebar.open { transform: translateX(0); }
  .burger { display: grid; place-items: center; }
  .scrim { display: block; position: fixed; inset: 0; z-index: 39; background: rgba(4, 8, 16, 0.55); }
}
</style>
