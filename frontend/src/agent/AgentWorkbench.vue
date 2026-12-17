<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, provide, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/modules/auth'
import { useThemeStore } from '@/store/modules/theme'
import { agentChatKey, agentArtifactsKey } from './keys'
import { useAgentChat } from './useAgentChat'
import { useAgentArtifacts } from './useAgentArtifacts'
import { refreshContextVersion } from './useContextData'
import { markDone } from './onboarding'
import AgentLeftRail from './AgentLeftRail.vue'
import AgentChatPane from './AgentChatPane.vue'
import AgentTracePanel from './AgentTracePanel.vue'
import AgentArtifactsPanel from './AgentArtifactsPanel.vue'
import AgentAutomations from './AgentAutomations.vue'
import './agent.css'

const router = useRouter()
const auth = useAuthStore()
const theme = useThemeStore()

const artifacts = useAgentArtifacts()
const chat = useAgentChat({
  onToolDone: (name, ok) => artifacts.onToolDone(name, ok),
  onReset: () => artifacts.deriveFrom(chat.messages),
  onTurnEnd: () => {
    markDone('chat')
    void refreshContextVersion()
  },
})
provide(agentChatKey, chat)
provide(agentArtifactsKey, artifacts)

const view = ref<'chat' | 'automations'>('chat')
const paneRef = ref<InstanceType<typeof AgentChatPane> | null>(null)

const width = ref(window.innerWidth)
const isCompact = computed(() => width.value < 1280)
const railOpen = ref(localStorage.getItem('aps_agent_rail') !== '0')
const sideOpen = ref(localStorage.getItem('aps_agent_side') !== '0')

const title = computed(() => {
  if (view.value === 'automations') return '自动巡检'
  const s = chat.sessions.find((x) => x.id === chat.chatId)
  return s?.title || '新会话'
})

function onResize() {
  width.value = window.innerWidth
}

watch(isCompact, (compact) => {
  if (compact) {
    railOpen.value = false
    sideOpen.value = false
  } else {
    railOpen.value = localStorage.getItem('aps_agent_rail') !== '0'
    sideOpen.value = localStorage.getItem('aps_agent_side') !== '0'
  }
})

function toggleRail() {
  railOpen.value = !railOpen.value
  if (!isCompact.value) localStorage.setItem('aps_agent_rail', railOpen.value ? '1' : '0')
}

function toggleSide() {
  sideOpen.value = !sideOpen.value
  if (!isCompact.value) localStorage.setItem('aps_agent_side', sideOpen.value ? '1' : '0')
}

function closeDrawers() {
  if (!isCompact.value) return
  railOpen.value = false
  sideOpen.value = false
}

function focusComposer() {
  paneRef.value?.focus()
}

function startNew() {
  chat.newChat()
  view.value = 'chat'
  closeDrawers()
  focusComposer()
}

function openAutomations() {
  view.value = 'automations'
  closeDrawers()
}

function openSession(id: number) {
  view.value = 'chat'
  void chat.openSession(id)
  closeDrawers()
}

function onFollowup(text: string) {
  if (!text || chat.streaming) return
  view.value = 'chat'
  void chat.send(text)
}

function onKeydown(e: KeyboardEvent) {
  const mod = e.ctrlKey || e.metaKey
  const key = e.key.toLowerCase()
  if (mod && key === 'n') {
    e.preventDefault()
    startNew()
  } else if (mod && key === 'k') {
    e.preventDefault()
    view.value = 'chat'
    focusComposer()
  } else if (e.key === 'Escape') {
    closeDrawers()
  }
}

onMounted(async () => {
  window.addEventListener('resize', onResize)
  document.addEventListener('keydown', onKeydown)
  if (isCompact.value) {
    railOpen.value = false
    sideOpen.value = false
  }
  if (!auth.user) {
    try {
      await auth.loadMe()
    } catch {
      router.replace({ name: 'login' })
      return
    }
  }
  if (!auth.canPlan) {
    router.replace({ name: 'dashboard' })
    return
  }
  void chat.loadSessions()
  void chat.loadRuntime()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  document.removeEventListener('keydown', onKeydown)
  chat.dispose()
})
</script>

<template>
  <div class="agent-wb" :class="{ compact: isCompact }">
    <!-- 左栏：会话与能力 -->
    <aside class="wb-rail" :class="{ open: railOpen }">
      <AgentLeftRail
        :view="view"
        @new="startNew"
        @open-automations="openAutomations"
        @open-session="openSession"
        @focus="focusComposer"
        @close="toggleRail"
      />
    </aside>

    <!-- 中栏：对话 -->
    <section class="wb-center">
      <header class="wb-topbar">
        <div class="wb-title">
          <NTooltip placement="bottom">
            <template #trigger>
              <button class="wb-icon-btn" aria-label="切换左栏" @click="toggleRail">
                <SvgIcon :icon="railOpen ? 'panelLeftClose' : 'panelLeft'" class="text-16px" />
              </button>
            </template>
            {{ railOpen ? '收起左栏' : '展开左栏' }}
          </NTooltip>
          <span class="wb-title-text">{{ title }}</span>
          <span v-if="chat.streaming" class="wb-title-sub">{{ chat.elapsed }}s</span>
        </div>
        <div class="wb-actions">
          <NTooltip placement="bottom">
            <template #trigger>
              <button class="wb-icon-btn" aria-label="切换主题" @click="theme.toggleDarkMode({ x: $event.clientX, y: $event.clientY })">
                <SvgIcon :icon="theme.darkMode ? 'sun' : 'moon'" class="text-16px" />
              </button>
            </template>
            {{ theme.darkMode ? '切换到亮色' : '切换到暗色' }}
          </NTooltip>
          <NTooltip v-if="auth.isAdmin" placement="bottom">
            <template #trigger>
              <button class="wb-icon-btn" aria-label="AI 配置" @click="router.push('/ai')">
                <SvgIcon icon="settings" class="text-16px" />
              </button>
            </template>
            AI 配置
          </NTooltip>
          <NTooltip placement="bottom">
            <template #trigger>
              <button
                class="wb-icon-btn"
                :class="{ on: sideOpen }"
                aria-label="切换右栏"
                @click="toggleSide"
              >
                <SvgIcon :icon="sideOpen ? 'panelRightClose' : 'panelRight'" class="text-16px" />
              </button>
            </template>
            {{ sideOpen ? '收起右栏' : '展开右栏' }}
          </NTooltip>
          <button class="wb-back" @click="router.push('/dashboard')">
            <SvgIcon icon="arrowLeft" class="text-14px" />返回看板
          </button>
        </div>
      </header>

      <div class="wb-body">
        <AgentChatPane v-if="view === 'chat'" ref="paneRef" />
        <AgentAutomations v-else @followup="onFollowup" @close="view = 'chat'" />
      </div>
    </section>

    <!-- 右栏：执行轨迹 + 产出卡片 -->
    <aside class="wb-side" :class="{ open: sideOpen }">
      <AgentTracePanel />
      <AgentArtifactsPanel />
    </aside>

    <div v-if="isCompact && (railOpen || sideOpen)" class="wb-scrim" @click="closeDrawers"></div>
  </div>
</template>

<style scoped>
.wb-rail, .wb-side { background: var(--bg-soft); display: none; flex-direction: column; height: 100%; flex: none; }
.wb-rail { width: var(--rail-w); border-right: 1px solid var(--line); }
.wb-side { width: var(--side-w); border-left: 1px solid var(--line); }
.wb-rail.open, .wb-side.open { display: flex; }

.wb-center { flex: 1; min-width: 0; display: flex; flex-direction: column; background: var(--panel); }
.wb-body { flex: 1; min-height: 0; display: flex; flex-direction: column; position: relative; }

/* 窄屏：左右栏改为抽屉 */
.compact .wb-rail, .compact .wb-side {
  position: fixed; top: 0; bottom: 0; z-index: 60; display: flex; box-shadow: var(--shadow-pop);
  transition: transform 0.28s var(--ease-out);
}
.compact .wb-rail { left: 0; transform: translateX(-100%); }
.compact .wb-side { right: 0; width: min(var(--side-w), 92vw); transform: translateX(100%); }
.compact .wb-rail.open, .compact .wb-side.open { transform: none; }
.wb-scrim {
  position: fixed; inset: 0; z-index: 55; background: rgba(2, 6, 16, 0.42);
  backdrop-filter: blur(2px); -webkit-backdrop-filter: blur(2px);
}

@media (max-width: 640px) {
  .wb-back { padding: 0 8px; }
  .wb-topbar { padding: 0 8px; }
}
</style>
