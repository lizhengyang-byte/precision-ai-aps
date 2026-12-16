<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useTabStore } from '../stores/tab'
import { useDataStore } from '../stores/data'
import { toast, toasts, dismiss } from '../toast'
import Sidebar from '../components/layout/Sidebar.vue'
import GlobalHeader from '../components/layout/GlobalHeader.vue'
import TabBar from '../components/layout/TabBar.vue'
import ChatSidebar from '../components/ChatSidebar.vue'
import AppIcon from '../components/common/AppIcon.vue'

const route = useRoute()
const tab = useTabStore()
const data = useDataStore()

const collapsed = ref(localStorage.getItem('aps_sider_collapsed') === '1')

watch(
  () => route.name,
  () => tab.sync(route),
  { immediate: true },
)

function toggleCollapse() {
  collapsed.value = !collapsed.value
  localStorage.setItem('aps_sider_collapsed', collapsed.value ? '1' : '0')
}

async function onRefresh() {
  try {
    await Promise.all([data.refresh(), data.refreshPlanStatus()])
    toast('排产数据已刷新', 'success')
  } catch {
    toast('刷新失败', 'error')
  }
}

const TOAST_ICON = { info: 'info', success: 'checkCircle', error: 'alert' } as const
</script>

<template>
  <div class="layout">
    <Sidebar :collapsed="collapsed" />

    <div class="main">
      <GlobalHeader @toggle-collapse="toggleCollapse" @refresh="onRefresh" />
      <TabBar />
      <!-- 顶部加载条：排产求解期间显示 -->
      <div class="progress-line" :class="{ on: data.loading || data.solving }"></div>
      <main class="content">
        <router-view v-slot="{ Component, route: r }">
          <transition name="fade-slide" mode="out-in">
            <component :is="Component" :key="r.name" />
          </transition>
        </router-view>
      </main>
    </div>

    <ChatSidebar />

    <div class="toasts" aria-live="polite">
      <transition-group name="slide">
        <div v-for="t in toasts" :key="t.id" class="toast" :class="t.type" @click="dismiss(t.id)">
          <span class="toast-ico"><AppIcon :name="TOAST_ICON[t.type]" :size="16" /></span>
          <span class="toast-msg">{{ t.message }}</span>
          <span class="toast-bar"></span>
        </div>
      </transition-group>
    </div>
  </div>
</template>

<style scoped>
.layout { display: flex; height: 100%; overflow: hidden; }
.main { flex: 1; display: flex; flex-direction: column; min-width: 0; position: relative; }
.content { flex: 1; overflow-y: auto; padding: 20px 22px 40px; scroll-behavior: smooth; }

/* 顶部加载条 */
.progress-line {
  position: absolute; top: 108px; left: 0; right: 0; height: 2px; z-index: 25;
  overflow: hidden; opacity: 0; transition: opacity 0.2s ease; pointer-events: none;
}
.progress-line.on { opacity: 1; }
.progress-line::after {
  content: ""; position: absolute; inset: 0; width: 34%;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
  animation: progress-indeterminate 1.1s ease-in-out infinite;
}

.toasts { position: fixed; right: 22px; bottom: 22px; z-index: 120; display: flex; flex-direction: column; gap: 10px; }
.toast {
  position: relative; overflow: hidden; cursor: pointer;
  display: flex; align-items: flex-start; gap: 10px;
  background: var(--panel); border: 1px solid var(--line); border-radius: 12px;
  padding: 12px 16px 13px 14px; font-size: 12.5px; color: var(--text-2); line-height: 1.55;
  box-shadow: var(--shadow-pop); max-width: 420px;
}
.toast::before {
  content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: var(--accent);
}
.toast.success::before { background: var(--ok); }
.toast.error::before { background: var(--bad); }
.toast-ico { flex: none; margin-top: 1px; color: var(--accent); display: inline-flex; }
.toast.success .toast-ico { color: var(--ok); }
.toast.error .toast-ico { color: var(--bad); }
.toast-msg { min-width: 0; word-break: break-word; }
/* 倒计时条 */
.toast-bar {
  position: absolute; left: 0; bottom: 0; height: 2px; width: 100%; transform-origin: left;
  background: currentColor; opacity: 0.28;
  animation: toast-shrink 3.6s linear forwards;
}
@keyframes toast-shrink { from { transform: scaleX(1); } to { transform: scaleX(0); } }

@media (max-width: 760px) {
  .content { padding: 14px 14px 30px; }
  .toasts { right: 12px; left: 12px; bottom: 12px; }
}
</style>
