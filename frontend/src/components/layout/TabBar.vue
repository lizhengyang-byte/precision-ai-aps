<script setup lang="ts">
import { onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useTabStore } from '../../stores/tab'
import AppIcon from '../common/AppIcon.vue'

const route = useRoute()
const router = useRouter()
const tab = useTabStore()

const ctx = reactive({ show: false, x: 0, y: 0, name: '' })
const track = ref<HTMLElement>()
const showLeft = ref(false)
const showRight = ref(false)

function onClose(e: MouseEvent, name: string) {
  e.stopPropagation()
  const target = tab.remove(name)
  if (target) router.push(target)
}

function onContext(e: MouseEvent, name: string) {
  e.preventDefault()
  ctx.name = name
  ctx.x = Math.min(e.clientX, window.innerWidth - 150)
  ctx.y = Math.min(e.clientY, window.innerHeight - 130)
  ctx.show = true
}

function closeCtx() {
  ctx.show = false
}

function menuClose() {
  const target = tab.remove(ctx.name)
  closeCtx()
  if (target) router.push(target)
}
function menuCloseOthers() {
  tab.closeOthers(ctx.name)
  closeCtx()
}
function menuCloseAll() {
  const target = tab.closeAll()
  closeCtx()
  router.push(target)
}

function onDoc() {
  if (ctx.show) closeCtx()
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape') closeCtx()
}

function updateArrows() {
  const el = track.value
  if (!el) return
  showLeft.value = el.scrollLeft > 4
  showRight.value = el.scrollLeft + el.clientWidth < el.scrollWidth - 4
}

function scrollBy(dir: number) {
  track.value?.scrollBy({ left: dir * 180, behavior: 'smooth' })
}

onMounted(() => {
  document.addEventListener('click', onDoc)
  document.addEventListener('keydown', onKeydown)
  updateArrows()
  window.addEventListener('resize', updateArrows)
})
onBeforeUnmount(() => {
  document.removeEventListener('click', onDoc)
  document.removeEventListener('keydown', onKeydown)
  window.removeEventListener('resize', updateArrows)
})
</script>

<template>
  <div class="tabbar">
    <transition name="fade">
      <button v-if="showLeft" class="scroll-btn left" aria-label="向左滚动" @click="scrollBy(-1)">
        <AppIcon name="chevronRight" :size="14" style="transform: rotate(180deg)" />
      </button>
    </transition>

    <div ref="track" class="tabs" @scroll="updateArrows">
      <transition-group name="tab">
        <div
          v-for="t in tab.tabs"
          :key="t.name"
          class="tab"
          :class="{ active: route.name === t.name }"
          @click="router.push(t.path)"
          @contextmenu="onContext($event, t.name)"
        >
          <AppIcon :name="t.icon" :size="15" class="tab-ico" />
          <span>{{ t.title }}</span>
          <button v-if="!t.affix" class="tab-close" title="关闭" @click="onClose($event, t.name)">
            <AppIcon name="close" :size="12" />
          </button>
          <span v-else class="tab-pin" v-tip="'固定页签'"><AppIcon name="pin" :size="11" /></span>
        </div>
      </transition-group>
    </div>

    <transition name="fade">
      <button v-if="showRight" class="scroll-btn right" aria-label="向右滚动" @click="scrollBy(1)">
        <AppIcon name="chevronRight" :size="14" />
      </button>
    </transition>

    <transition name="pop">
      <div v-if="ctx.show" class="ctx" :style="{ left: ctx.x + 'px', top: ctx.y + 'px' }" @click.stop>
        <button class="ctx-item" @click="menuClose"><AppIcon name="close" :size="14" />关闭当前</button>
        <button class="ctx-item" @click="menuCloseOthers"><AppIcon name="layers" :size="14" />关闭其他</button>
        <button class="ctx-item" @click="menuCloseAll"><AppIcon name="refresh" :size="14" />关闭全部</button>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.tabbar {
  height: 44px; flex: none; display: flex; align-items: stretch; position: relative; z-index: 20;
  background: color-mix(in srgb, var(--panel) 55%, transparent);
  border-bottom: 1px solid var(--line);
}
.tabs {
  flex: 1; display: flex; align-items: flex-end; padding: 6px 12px 0; gap: 5px;
  overflow-x: auto; scrollbar-width: none; scroll-behavior: smooth;
}
.tabs::-webkit-scrollbar { display: none; }

.tab {
  position: relative; display: flex; align-items: center; gap: 7px; padding: 0 10px; height: 32px; flex: none;
  font-size: 12px; color: var(--text-3); cursor: pointer; white-space: nowrap; user-select: none;
  border-radius: 9px 9px 0 0; border: 1px solid transparent; border-bottom: none;
  transition: color 0.16s ease, background 0.16s ease, border-color 0.16s ease, padding 0.2s var(--ease-out);
}
.tab:hover { color: var(--text-bright); background: var(--accent-wash); }
.tab-ico { color: var(--text-4); transition: color 0.16s ease, transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1); }
.tab:hover .tab-ico { transform: translateY(-1px); }
.tab.active {
  color: var(--accent); font-weight: 600;
  background: var(--panel); border-color: var(--line);
  box-shadow: 0 -4px 14px -6px var(--accent-ring);
}
.tab.active .tab-ico { color: var(--accent); }
/* 激活指示线：从中间向两侧展开 */
.tab::after {
  content: ""; position: absolute; left: 50%; right: 50%; bottom: -1px; height: 2px;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
  transition: left 0.26s var(--ease-out), right 0.26s var(--ease-out);
}
.tab.active::after { left: 0; right: 0; }

.tab-close, .tab-pin {
  width: 16px; height: 16px; border-radius: 50%; border: none; background: transparent;
  color: var(--text-4); display: grid; place-items: center; padding: 0; flex: none;
  transition: background 0.15s ease, color 0.15s ease, transform 0.2s var(--ease-spring);
}
.tab-close { cursor: pointer; }
.tab-close:hover { background: color-mix(in srgb, var(--bad) 20%, transparent); color: var(--bad-soft); transform: rotate(90deg); }
.tab-pin { opacity: 0; width: 0; overflow: hidden; transition: opacity 0.15s ease, width 0.2s var(--ease-out); }
.tab.active .tab-pin { opacity: 0.6; width: 16px; }

.scroll-btn {
  width: 28px; flex: none; border: none; background: transparent; color: var(--text-3); cursor: pointer;
  display: grid; place-items: center; transition: color 0.15s ease, background 0.15s ease;
}
.scroll-btn:hover { color: var(--accent); background: var(--accent-wash); }

.ctx {
  position: fixed; z-index: 90; min-width: 136px; padding: 6px;
  background: var(--panel); border: 1px solid var(--line); border-radius: 11px; box-shadow: var(--shadow-pop);
  transform-origin: top left;
}
.ctx-item {
  display: flex; align-items: center; gap: 8px; width: 100%; padding: 8px 10px; font: inherit; font-size: 12.5px;
  border: none; border-radius: 7px; background: transparent; color: var(--text-2); cursor: pointer; text-align: left;
  transition: background 0.14s ease, color 0.14s ease, transform 0.14s var(--ease-out);
}
.ctx-item:hover { background: var(--accent-wash); color: var(--accent); transform: translateX(2px); }

/* 页签进出场 */
.tab-enter-active, .tab-leave-active { transition: all 0.24s cubic-bezier(0.16, 1, 0.3, 1); }
.tab-enter-from { opacity: 0; transform: translateX(-14px) scale(0.9); }
.tab-leave-to { opacity: 0; transform: translateY(-8px) scale(0.9); }
.tab-move { transition: transform 0.24s cubic-bezier(0.16, 1, 0.3, 1); }
</style>
