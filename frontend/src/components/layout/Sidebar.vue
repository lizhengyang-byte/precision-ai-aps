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

function go(name: string) {
  if (route.name !== name) router.push({ name })
}
</script>

<template>
  <aside class="sider" :class="{ collapsed }">
    <!-- 品牌 -->
    <div class="brand">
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
      <button
        v-for="item in menus"
        :key="item.name"
        class="menu-item"
        :class="{ active: route.name === item.name }"
        :title="collapsed ? item.title : undefined"
        @click="go(item.name)"
      >
        <span class="menu-ico"><AppIcon :name="item.icon" :size="19" /></span>
        <span class="menu-label">{{ item.title }}</span>
        <span class="menu-active-dot"></span>
      </button>
    </nav>

    <!-- 底部 -->
    <div class="sider-foot">
      <div class="foot-badge">
        <span class="pulse"></span>
        <span v-if="!collapsed">数智排产引擎 · v1.1</span>
      </div>
    </div>
  </aside>
</template>

<style scoped>
.sider {
  width: 240px; flex: none; display: flex; flex-direction: column;
  background: linear-gradient(180deg, #0b1322 0%, #0a101d 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  transition: width 0.24s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
}
.sider.collapsed { width: 68px; }

.brand {
  height: 64px; flex: none; display: flex; align-items: center; gap: 12px;
  padding: 0 16px; border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  white-space: nowrap; overflow: hidden;
}
.brand-mark {
  width: 36px; height: 36px; flex: none; border-radius: 10px; display: grid; place-items: center;
  color: #fff; background: linear-gradient(135deg, #5a97ff, #3b76e8);
  box-shadow: 0 6px 18px rgba(79, 140, 255, 0.4);
}
.brand-text { display: flex; flex-direction: column; line-height: 1.25; min-width: 0; }
.brand-text strong { font-size: 14px; font-weight: 650; letter-spacing: 0.3px; color: #eaf2ff; }
.brand-text span { font-size: 10px; color: #6f83a3; margin-top: 2px; }

.menu { flex: 1; padding: 10px 10px; overflow-y: auto; overflow-x: hidden; display: flex; flex-direction: column; gap: 3px; }
.menu-group-label {
  font-size: 10px; color: #566b8a; letter-spacing: 1.5px; padding: 8px 10px 6px;
  white-space: nowrap; transition: opacity 0.15s ease;
}
.collapsed .menu-group-label { opacity: 0; padding: 4px 0; height: 14px; overflow: hidden; }

.menu-item {
  position: relative; display: flex; align-items: center; gap: 12px; width: 100%; text-align: left;
  padding: 11px 13px; border: none; border-radius: 10px; background: transparent;
  color: #a7b8cf; font: inherit; font-size: 13px; cursor: pointer;
  transition: background 0.16s ease, color 0.16s ease; white-space: nowrap;
}
.menu-item:hover { color: #eaf2ff; background: rgba(255, 255, 255, 0.05); }
.menu-ico { flex: none; display: grid; place-items: center; color: #7f95b5; transition: color 0.16s ease; }
.menu-item:hover .menu-ico { color: #bcd3f5; }
.menu-label { flex: 1; overflow: hidden; text-overflow: ellipsis; transition: opacity 0.16s ease; }
.menu-active-dot { width: 4px; height: 4px; border-radius: 50%; background: transparent; }

.menu-item.active {
  color: #ffffff; font-weight: 600;
  background: linear-gradient(90deg, rgba(79, 140, 255, 0.22), rgba(79, 140, 255, 0.06));
  box-shadow: inset 0 0 0 1px rgba(79, 140, 255, 0.28);
}
.menu-item.active .menu-ico { color: #7db0ff; }
.menu-item.active::before {
  content: ""; position: absolute; left: -10px; top: 50%; transform: translateY(-50%);
  width: 3px; height: 20px; border-radius: 0 3px 3px 0; background: linear-gradient(180deg, #7db0ff, #4f8cff);
}

/* 折叠态：隐藏文字，图标居中 */
.collapsed .menu-item { justify-content: center; padding: 11px 0; gap: 0; }
.collapsed .menu-label, .collapsed .menu-active-dot { display: none; }
.collapsed .menu-item.active::before { left: -10px; }

.sider-foot { flex: none; padding: 14px 16px; border-top: 1px solid rgba(255, 255, 255, 0.06); white-space: nowrap; }
.foot-badge { display: flex; align-items: center; gap: 8px; font-size: 10px; color: #566b8a; }
.pulse { width: 7px; height: 7px; border-radius: 50%; background: #34d399; box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.18); flex: none; }
.collapsed .sider-foot { padding: 14px 0; display: flex; justify-content: center; }
</style>
