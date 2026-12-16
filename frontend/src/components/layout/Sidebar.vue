<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { MENU_ROUTES } from '../../router'
import AppIcon from '../common/AppIcon.vue'

const props = defineProps<{ collapsed: boolean }>()

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const menus = computed(() =>
  MENU_ROUTES.filter((m) => !m.roles || (auth.user && m.roles.includes(auth.role))),
)

/** 当前激活项的索引，用于指示条的滑入位置 */
const activeIndex = computed(() => menus.value.findIndex((m) => m.name === route.name))

function go(name: string) {
  if (route.name !== name) router.push({ name })
}
</script>

<template>
  <aside class="sider" :class="{ collapsed }">
    <!-- 背景装饰：网格 + 光晕 -->
    <div class="sider-grid"></div>
    <div class="sider-glow"></div>

    <!-- 品牌 -->
    <div class="brand" @click="go('dashboard')">
      <div class="brand-mark">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M12 3l7 3v5c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z" />
          <path d="M9 12l2 2 4-4" />
        </svg>
      </div>
      <div class="brand-text">
        <strong>精密加工排产</strong>
        <span>APS · 智能排产管控</span>
      </div>
    </div>

    <!-- 菜单 -->
    <nav class="menu">
      <div class="menu-group-label">工作台</div>
      <div class="menu-list">
        <!-- 激活指示：跟随当前路由滑动的发光条 -->
        <div
          class="menu-indicator"
          :style="{ transform: `translateY(${Math.max(activeIndex, 0) * 46 + 10}px)`, opacity: activeIndex < 0 ? 0 : 1 }"
        ></div>
        <button
          v-for="item in menus"
          :key="item.name"
          v-tip.right="collapsed ? item.title : ''"
          class="menu-item"
          :class="{ active: route.name === item.name }"
          @click="go(item.name)"
        >
          <span class="menu-ico"><AppIcon :name="item.icon" :size="19" /></span>
          <span class="menu-label">{{ item.title }}</span>
          <span class="menu-arrow"><AppIcon name="chevronRight" :size="13" /></span>
        </button>
      </div>
    </nav>

    <!-- 底部：引擎状态 -->
    <div class="sider-foot">
      <div class="foot-badge" v-tip.right="collapsed ? '数智排产引擎 v1.1 · 运行中' : ''">
        <span class="pulse"></span>
        <span class="foot-text">
          <strong>数智排产引擎</strong>
          <em>v1.1 · 运行中</em>
        </span>
      </div>
    </div>
  </aside>
</template>

<style scoped>
.sider {
  position: relative;
  width: 240px; flex: none; display: flex; flex-direction: column;
  background: linear-gradient(180deg, #0b1322 0%, #0a101d 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  transition: width 0.26s cubic-bezier(0.16, 1, 0.3, 1);
  overflow: hidden;
}
.sider.collapsed { width: 68px; }

.sider-grid {
  position: absolute; inset: 0; opacity: 0.035; pointer-events: none;
  background-image: linear-gradient(rgba(255, 255, 255, 0.7) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.7) 1px, transparent 1px);
  background-size: 32px 32px;
  -webkit-mask-image: radial-gradient(ellipse at 30% 0%, #000 20%, transparent 65%);
  mask-image: radial-gradient(ellipse at 30% 0%, #000 20%, transparent 65%);
}
.sider-glow {
  position: absolute; top: -120px; left: -80px; width: 300px; height: 300px; border-radius: 50%;
  background: rgba(79, 140, 255, 0.2); filter: blur(90px); pointer-events: none;
}

.brand {
  position: relative; z-index: 1;
  height: 64px; flex: none; display: flex; align-items: center; gap: 12px;
  padding: 0 16px; border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  white-space: nowrap; overflow: hidden; cursor: pointer;
}
.brand-mark {
  position: relative; width: 36px; height: 36px; flex: none; border-radius: 10px; display: grid; place-items: center;
  color: #fff; background: linear-gradient(135deg, #5a97ff, #3b76e8);
  box-shadow: 0 6px 18px rgba(79, 140, 255, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.25);
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.brand:hover .brand-mark { transform: rotate(-6deg) scale(1.06); }
.brand-text { display: flex; flex-direction: column; line-height: 1.25; min-width: 0; }
.brand-text strong { font-size: 14px; font-weight: 650; letter-spacing: 0.3px; color: #eaf2ff; }
.brand-text span { font-size: 10px; color: #6f83a3; margin-top: 2px; }

.menu { position: relative; z-index: 1; flex: 1; padding: 10px; overflow-y: auto; overflow-x: hidden; }
.menu::-webkit-scrollbar { width: 0; }
.menu-group-label {
  font-size: 10px; color: #566b8a; letter-spacing: 1.5px; padding: 8px 10px 6px;
  white-space: nowrap; transition: opacity 0.15s ease;
}
.collapsed .menu-group-label { opacity: 0; padding: 4px 0; height: 14px; overflow: hidden; }

.menu-list { position: relative; display: flex; flex-direction: column; gap: 0; }

.menu-item {
  position: relative; display: flex; align-items: center; gap: 12px; width: 100%; height: 46px; text-align: left;
  padding: 0 13px; border: none; border-radius: 10px; background: transparent;
  color: #a7b8cf; font: inherit; font-size: 13px; cursor: pointer;
  transition: background 0.18s ease, color 0.18s ease; white-space: nowrap;
}
.menu-item:hover { color: #eaf2ff; background: rgba(255, 255, 255, 0.05); }
.menu-item:active { transform: scale(0.985); }
.menu-ico { flex: none; display: grid; place-items: center; color: #7f95b5; transition: color 0.18s ease, transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1); }
.menu-item:hover .menu-ico { color: #bcd3f5; transform: scale(1.1); }
.menu-label { flex: 1; overflow: hidden; text-overflow: ellipsis; transition: opacity 0.16s ease; }
.menu-arrow { opacity: 0; transform: translateX(-6px); transition: opacity 0.18s ease, transform 0.22s var(--ease-out); color: #7db0ff; display: inline-flex; }
.menu-item:hover .menu-arrow { opacity: 0.55; transform: none; }

.menu-item.active {
  color: #ffffff; font-weight: 600;
  background: linear-gradient(90deg, rgba(79, 140, 255, 0.24), rgba(79, 140, 255, 0.05));
  box-shadow: inset 0 0 0 1px rgba(79, 140, 255, 0.26);
}
.menu-item.active .menu-ico { color: #7db0ff; }
.menu-item.active .menu-arrow { opacity: 1; transform: none; }

/* 滑动指示条：路由切换时平滑移动到新菜单项 */
.menu-indicator {
  position: absolute; left: 0; top: 0; width: 3px; height: 26px; border-radius: 0 3px 3px 0;
  background: linear-gradient(180deg, #9cc4ff, #4f8cff);
  box-shadow: 0 0 12px rgba(79, 140, 255, 0.9);
  transition: transform 0.34s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.2s ease;
  pointer-events: none;
}

/* 折叠态：隐藏文字，图标居中 */
.collapsed .menu-item { justify-content: center; padding: 0; gap: 0; }
.collapsed .menu-label, .collapsed .menu-arrow { display: none; }
.collapsed .menu-indicator { left: 0; }

.sider-foot { position: relative; z-index: 1; flex: none; padding: 14px 16px; border-top: 1px solid rgba(255, 255, 255, 0.06); white-space: nowrap; }
.foot-badge { display: flex; align-items: center; gap: 10px; }
.pulse {
  position: relative; width: 7px; height: 7px; border-radius: 50%; background: #34d399; flex: none;
  box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.18);
}
.pulse::after {
  content: ""; position: absolute; inset: -3px; border-radius: 50%;
  border: 1px solid #34d399; animation: ping 2.4s cubic-bezier(0, 0, 0.2, 1) infinite;
}
.foot-text { display: flex; flex-direction: column; line-height: 1.3; }
.foot-text strong { font-size: 11px; font-weight: 600; color: #8ba0bf; }
.foot-text em { font-style: normal; font-size: 10px; color: #566b8a; }
.collapsed .sider-foot { padding: 14px 0; display: flex; justify-content: center; }
.collapsed .foot-text { display: none; }

@keyframes ping { 0% { transform: scale(1); opacity: 0.7; } 80%, 100% { transform: scale(2.4); opacity: 0; } }
</style>
