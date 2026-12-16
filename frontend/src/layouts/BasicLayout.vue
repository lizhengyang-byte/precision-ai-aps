<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useTabStore } from '../stores/tab'
import { useDataStore } from '../stores/data'
import { toast, toasts } from '../toast'
import Sidebar from '../components/layout/Sidebar.vue'
import GlobalHeader from '../components/layout/GlobalHeader.vue'
import TabBar from '../components/layout/TabBar.vue'
import ChatSidebar from '../components/ChatSidebar.vue'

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
</script>

<template>
  <div class="layout">
    <Sidebar :collapsed="collapsed" />

    <div class="main">
      <GlobalHeader @toggle-collapse="toggleCollapse" @refresh="onRefresh" />
      <TabBar />
      <main class="content">
        <router-view v-slot="{ Component }">
          <transition name="fade-slide" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>

    <ChatSidebar />

    <div class="toasts">
      <transition-group name="slide">
        <div v-for="t in toasts" :key="t.id" class="toast" :class="t.type">
          <span class="toast-dot"></span>{{ t.message }}
        </div>
      </transition-group>
    </div>
  </div>
</template>

<style scoped>
.layout { display: flex; height: 100%; overflow: hidden; }
.main { flex: 1; display: flex; flex-direction: column; min-width: 0; }
.content { flex: 1; overflow-y: auto; padding: 20px 22px 40px; }

.toasts { position: fixed; right: 22px; bottom: 22px; z-index: 120; display: flex; flex-direction: column; gap: 10px; }
.toast {
  display: flex; align-items: center; gap: 9px;
  background: var(--panel); border: 1px solid var(--line); border-radius: 11px;
  padding: 12px 16px; font-size: 12.5px; color: var(--text-2);
  box-shadow: var(--shadow-pop); max-width: 420px;
}
.toast-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--accent); flex: none; }
.toast.success .toast-dot { background: var(--ok); }
.toast.error .toast-dot { background: var(--bad); }

@media (max-width: 760px) {
  .content { padding: 14px 14px 30px; }
}
</style>
