<script setup lang="ts">
import { onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useTabStore } from '../../stores/tab'
import AppIcon from '../common/AppIcon.vue'

const route = useRoute()
const router = useRouter()
const tab = useTabStore()

const ctx = reactive({ show: false, x: 0, y: 0, name: '' })

function onClose(e: MouseEvent, name: string) {
  e.stopPropagation()
  const target = tab.remove(name)
  if (target) router.push(target)
}

function onContext(e: MouseEvent, name: string) {
  e.preventDefault()
  ctx.name = name
  ctx.x = e.clientX
  ctx.y = e.clientY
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

function onDoc(e: MouseEvent) {
  if (ctx.show) closeCtx()
}

onMounted(() => document.addEventListener('click', onDoc))
onBeforeUnmount(() => document.removeEventListener('click', onDoc))
</script>

<template>
  <div class="tabbar">
    <div class="tabs">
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
      </div>
    </div>

    <transition name="pop">
      <div v-if="ctx.show" class="ctx" :style="{ left: ctx.x + 'px', top: ctx.y + 'px' }" @click.stop>
        <button class="ctx-item" @click="menuClose"><AppIcon name="close" :size="14" />关闭当前</button>
        <button class="ctx-item" @click="menuCloseOthers"><AppIcon name="dot" :size="14" />关闭其他</button>
        <button class="ctx-item" @click="menuCloseAll"><AppIcon name="refresh" :size="14" />关闭全部</button>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.tabbar {
  height: 42px; flex: none; display: flex; align-items: stretch;
  background: color-mix(in srgb, var(--panel) 55%, transparent);
  border-bottom: 1px solid var(--line);
  position: relative; z-index: 20;
}
.tabs { display: flex; align-items: stretch; padding: 6px 12px 0; gap: 5px; overflow-x: auto; scrollbar-width: none; }
.tabs::-webkit-scrollbar { display: none; }

.tab {
  display: flex; align-items: center; gap: 7px; padding: 0 10px; height: 32px;
  font-size: 12px; color: var(--text-3); cursor: pointer; white-space: nowrap;
  border-radius: 8px 8px 0 0; border: 1px solid transparent; border-bottom: none;
  position: relative; transition: all 0.15s ease; user-select: none;
}
.tab:hover { color: var(--text-bright); background: var(--accent-wash); }
.tab-ico { color: var(--text-4); transition: color 0.15s ease; }
.tab.active {
  color: var(--accent); font-weight: 600;
  background: var(--panel); border-color: var(--line);
}
.tab.active .tab-ico { color: var(--accent); }
.tab.active::after {
  content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 2px;
  background: var(--accent); border-radius: 2px 2px 0 0;
}
.tab-close {
  width: 16px; height: 16px; border-radius: 50%; border: none; background: transparent;
  color: var(--text-4); cursor: pointer; display: grid; place-items: center; padding: 0;
  transition: all 0.15s ease;
}
.tab-close:hover { background: color-mix(in srgb, var(--bad) 20%, transparent); color: var(--bad-soft); }

.ctx {
  position: fixed; z-index: 90; min-width: 132px; padding: 6px;
  background: var(--panel); border: 1px solid var(--line); border-radius: 10px; box-shadow: var(--shadow-pop);
}
.ctx-item {
  display: flex; align-items: center; gap: 8px; width: 100%; padding: 8px 10px; font: inherit; font-size: 12.5px;
  border: none; border-radius: 7px; background: transparent; color: var(--text-2); cursor: pointer; text-align: left;
  transition: all 0.14s ease;
}
.ctx-item:hover { background: var(--accent-wash); color: var(--accent); }
</style>
