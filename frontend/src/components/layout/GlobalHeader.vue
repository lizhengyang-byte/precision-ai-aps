<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { useThemeStore, ACCENT_PRESETS } from '../../stores/theme'
import { useTabStore } from '../../stores/tab'
import AppIcon from '../common/AppIcon.vue'
import GlobalBreadcrumb from './GlobalBreadcrumb.vue'

const emit = defineEmits<{ (e: 'toggle-collapse'): void; (e: 'refresh'): void }>()

const router = useRouter()
const auth = useAuthStore()
const theme = useThemeStore()
const tab = useTabStore()

const isFull = ref(false)
const themeOpen = ref(false)
const userOpen = ref(false)
const themePanel = ref<HTMLElement>()
const userPanel = ref<HTMLElement>()

const roleLabel: Record<string, string> = {
  admin: '管理员', planner: '计划员', operator: '操作工', viewer: '访客',
}

function onDocClick(e: MouseEvent) {
  if (themeOpen.value && themePanel.value && !themePanel.value.contains(e.target as Node)) themeOpen.value = false
  if (userOpen.value && userPanel.value && !userPanel.value.contains(e.target as Node)) userOpen.value = false
}

function toggleFull() {
  if (document.fullscreenElement) document.exitFullscreen()
  else document.documentElement.requestFullscreen()
}

function logout() {
  userOpen.value = false
  auth.logout()
  tab.reset()
  router.push({ name: 'login' })
}

onMounted(() => {
  document.addEventListener('click', onDocClick)
  document.addEventListener('fullscreenchange', () => (isFull.value = !!document.fullscreenElement))
})
onBeforeUnmount(() => {
  document.removeEventListener('click', onDocClick)
})
</script>

<template>
  <header class="header">
    <div class="left">
      <button class="hdr-btn" title="折叠/展开菜单" @click="emit('toggle-collapse')">
        <AppIcon name="menu" :size="19" />
      </button>
      <GlobalBreadcrumb />
    </div>

    <div class="right">
      <button class="hdr-btn" title="刷新排产数据" @click="emit('refresh')">
        <AppIcon name="refresh" :size="17" />
      </button>

      <button class="hdr-btn" title="全屏" @click="toggleFull">
        <AppIcon :name="isFull ? 'fullscreenExit' : 'fullscreen'" :size="17" />
      </button>

      <!-- 主题下拉 -->
      <div ref="themePanel" class="dd-wrap">
        <button class="hdr-btn" :class="{ on: themeOpen }" title="外观设置" @click="themeOpen = !themeOpen">
          <AppIcon name="settings" :size="17" />
        </button>
        <transition name="pop">
          <div v-if="themeOpen" class="dd panel theme-panel">
            <div class="dd-title">外观设置</div>
            <div class="row-label">主题模式</div>
            <div class="seg">
              <button class="seg-item" :class="{ on: theme.mode === 'light' }" @click="theme.setMode('light')">
                <AppIcon name="sun" :size="15" /> 亮色
              </button>
              <button class="seg-item" :class="{ on: theme.mode === 'dark' }" @click="theme.setMode('dark')">
                <AppIcon name="moon" :size="15" /> 暗色
              </button>
            </div>
            <div class="row-label">主题色</div>
            <div class="swatches">
              <button
                v-for="p in ACCENT_PRESETS"
                :key="p.color"
                class="swatch"
                :class="{ on: theme.accent.toLowerCase() === p.color }"
                :style="{ background: p.color }"
                :title="p.name"
                @click="theme.setAccent(p.color)"
              ></button>
            </div>
          </div>
        </transition>
      </div>

      <!-- 用户下拉 -->
      <div ref="userPanel" class="dd-wrap">
        <button class="user-chip" :class="{ on: userOpen }" @click="userOpen = !userOpen">
          <span class="avatar">{{ auth.displayName.slice(0, 1) }}</span>
          <span class="user-meta">
            <strong>{{ auth.displayName }}</strong>
            <em>{{ roleLabel[auth.role] || auth.role }}</em>
          </span>
          <AppIcon name="chevronDown" :size="14" class="caret" />
        </button>
        <transition name="pop">
          <div v-if="userOpen" class="dd panel user-panel">
            <div class="user-card">
              <span class="avatar lg">{{ auth.displayName.slice(0, 1) }}</span>
              <div>
                <strong>{{ auth.displayName }}</strong>
                <em>@{{ auth.user?.username }} · {{ roleLabel[auth.role] || auth.role }}</em>
              </div>
            </div>
            <div class="dd-sep"></div>
            <button class="dd-item danger" @click="logout">
              <AppIcon name="logout" :size="16" /> 退出登录
            </button>
          </div>
        </transition>
      </div>
    </div>
  </header>
</template>

<style scoped>
.header {
  height: 64px; flex: none; display: flex; align-items: center; justify-content: space-between;
  padding: 0 18px; gap: 12px;
  background: color-mix(in srgb, var(--panel) 82%, transparent);
  border-bottom: 1px solid var(--line);
  backdrop-filter: blur(12px);
  position: relative; z-index: 30;
}
.left, .right { display: flex; align-items: center; gap: 6px; }

.hdr-btn {
  width: 36px; height: 36px; border-radius: 9px; border: none; background: transparent;
  color: var(--text-3); cursor: pointer; display: grid; place-items: center; transition: all 0.15s ease;
}
.hdr-btn:hover, .hdr-btn.on { color: var(--accent); background: var(--accent-wash); }

.dd-wrap { position: relative; }

.user-chip {
  display: flex; align-items: center; gap: 9px; padding: 4px 8px 4px 5px;
  border: 1px solid transparent; border-radius: 999px; background: transparent; cursor: pointer;
  transition: all 0.15s ease;
}
.user-chip:hover, .user-chip.on { background: var(--accent-wash); border-color: var(--line); }
.avatar {
  width: 30px; height: 30px; border-radius: 50%; flex: none; display: grid; place-items: center;
  font-weight: 650; color: #fff; font-size: 13px;
  background: linear-gradient(135deg, #22d3ee, #4f8cff);
}
.avatar.lg { width: 42px; height: 42px; font-size: 17px; }
.user-meta { display: flex; flex-direction: column; line-height: 1.2; text-align: left; min-width: 0; }
.user-meta strong { font-size: 12.5px; color: var(--text-bright); font-weight: 600; }
.user-meta em { font-style: normal; font-size: 10px; color: var(--text-4); }
.caret { color: var(--text-4); }

/* 下拉面板 */
.dd.panel {
  position: absolute; top: calc(100% + 10px); right: 0; z-index: 60;
  background: var(--panel); border: 1px solid var(--line); border-radius: 12px;
  box-shadow: var(--shadow-pop); padding: 14px; min-width: 220px;
}
.dd-title { font-size: 13px; font-weight: 650; color: var(--text-bright); margin-bottom: 12px; }
.row-label { font-size: 11px; color: var(--text-4); margin: 12px 0 7px; }
.theme-panel { min-width: 240px; }

.seg { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; background: var(--deep); border-radius: 9px; padding: 4px; }
.seg-item {
  display: flex; align-items: center; justify-content: center; gap: 6px; font: inherit; font-size: 12px;
  padding: 7px; border-radius: 7px; border: none; background: transparent; color: var(--text-3); cursor: pointer;
  transition: all 0.15s ease;
}
.seg-item.on { background: var(--panel); color: var(--accent); font-weight: 600; box-shadow: var(--shadow); }

.swatches { display: flex; gap: 9px; flex-wrap: wrap; }
.swatch {
  width: 26px; height: 26px; border-radius: 50%; border: 2px solid transparent; cursor: pointer;
  transition: transform 0.15s ease, box-shadow 0.15s ease; box-shadow: inset 0 0 0 2px rgba(255,255,255,0.25);
}
.swatch:hover { transform: scale(1.12); }
.swatch.on { border-color: var(--text-bright); box-shadow: 0 0 0 3px var(--accent-ring); }

.user-card { display: flex; align-items: center; gap: 12px; padding: 2px 2px 4px; }
.user-card strong { display: block; font-size: 14px; color: var(--text-bright); }
.user-card em { font-style: normal; font-size: 11px; color: var(--text-4); }
.dd-sep { height: 1px; background: var(--line-soft); margin: 12px 0 8px; }
.dd-item {
  display: flex; align-items: center; gap: 9px; width: 100%; padding: 9px 10px; font: inherit; font-size: 13px;
  border: none; border-radius: 8px; background: transparent; color: var(--text-2); cursor: pointer;
  transition: all 0.15s ease;
}
.dd-item:hover { background: var(--accent-wash); color: var(--accent); }
.dd-item.danger { color: var(--bad-soft); }
.dd-item.danger:hover { background: color-mix(in srgb, var(--bad) 12%, transparent); color: var(--bad-soft); }

@media (max-width: 640px) {
  .user-meta { display: none; }
}
</style>
