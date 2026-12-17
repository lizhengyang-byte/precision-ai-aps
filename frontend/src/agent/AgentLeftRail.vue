<script setup lang="ts">
import { computed, inject, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, apiError } from '../api'
import { toast } from '../toast'
import { useAuthStore } from '@/store/modules/auth'
import { agentChatKey } from './keys'
import { engineLabel } from './useAgentChat'
import { CATEGORY_ICONS, toolExample, toolLabel, WRITE_TOOLS } from './toolMeta'
import { onboarding } from './onboarding'
import type { AgentTool, ChatSessionItem } from '../types'

const props = defineProps<{ view: string }>()
const emit = defineEmits<{
  (e: 'new'): void
  (e: 'open-automations'): void
  (e: 'open-skills'): void
  (e: 'open-session', id: number): void
  (e: 'focus'): void
  (e: 'close'): void
}>()

const router = useRouter()
const auth = useAuthStore()
const chat = inject(agentChatKey)!

const search = ref('')
const searching = ref(false)
const tools = ref<AgentTool[]>([])
const toolsOpen = ref(false)
const toolsLoading = ref(false)

const dayKey = (d: Date) => `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`

const groups = computed(() => {
  const q = search.value.trim().toLowerCase()
  const now = new Date()
  const today = dayKey(now)
  const yesterday = dayKey(new Date(now.getTime() - 86400000))
  const weekAgo = now.getTime() - 7 * 86400000
  const out: Array<{ label: string; items: ChatSessionItem[] }> = [
    { label: '今天', items: [] },
    { label: '昨天', items: [] },
    { label: '本周', items: [] },
    { label: '更早', items: [] },
  ]
  for (const s of chat.sessions) {
    if (q && !(s.title || '').toLowerCase().includes(q) && !(s.preview || '').toLowerCase().includes(q)) continue
    const d = new Date(s.updated_at)
    const k = dayKey(d)
    const idx = k === today ? 0 : k === yesterday ? 1 : d.getTime() >= weekAgo ? 2 : 3
    out[idx].items.push(s)
  }
  return out.filter((g) => g.items.length)
})

const toolGroups = computed(() => {
  const map = new Map<string, AgentTool[]>()
  for (const t of tools.value) {
    if (!map.has(t.category)) map.set(t.category, [])
    map.get(t.category)!.push(t)
  }
  return [...map.entries()].map(([category, items]) => ({
    category,
    icon: CATEGORY_ICONS[category] || 'tool',
    items,
  }))
})

const ONBOARD: Array<{ key: 'chat' | 'ctx' | 'write' | 'auto'; title: string; desc: string; action?: string }> = [
  { key: 'chat', title: '开始会话', desc: '问一句「现在最该担心哪张订单」，看它怎么查、查了什么。', action: '向我展示' },
  { key: 'ctx', title: '引用上下文', desc: '在输入框点「+」，把订单、设备或人员挂到这一轮提问上。' },
  { key: 'write', title: '切到可执行', desc: '默认只读；需要排产、报工、登记异常时再打开。' },
  { key: 'auto', title: '设置自动巡检', desc: '每天几点自动跑一次预警扫描，结果留在巡检记录里。', action: '去设置' },
]
const doneCount = computed(() => Object.values(onboarding.done).filter(Boolean).length)

function timeOf(iso: string) {
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  const today = dayKey(new Date()) === dayKey(d)
  const hm = `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
  return today ? hm : `${d.getMonth() + 1}-${String(d.getDate()).padStart(2, '0')}`
}

function toggleSearch() {
  searching.value = !searching.value
  if (!searching.value) search.value = ''
}

async function toggleTools() {
  toolsOpen.value = !toolsOpen.value
  if (toolsOpen.value && !tools.value.length) {
    toolsLoading.value = true
    try {
      const { data } = await api.agentTools()
      tools.value = data
    } catch (e) {
      toast(apiError(e), 'error')
    } finally {
      toolsLoading.value = false
    }
  }
}

function useTool(t: AgentTool) {
  if (!t.enabled) {
    toast('该工具已在 AI 配置里关闭', 'info')
    return
  }
  if (WRITE_TOOLS.has(t.name) && chat.mode === 'read') {
    toast('只读模式下不能执行该工具，先在输入框左下角切到「可执行」', 'info')
    return
  }
  const example = toolExample(t.name)
  if (!example) return
  chat.draft = example
  emit('focus')
}

function onboardAction(key: string) {
  if (key === 'chat') {
    chat.draft = '现在最该担心哪张订单？'
    emit('focus')
  } else if (key === 'auto') {
    emit('open-automations')
  }
}

onMounted(() => {
  if (!tools.value.length) {
    void api.agentTools().then(({ data }) => (tools.value = data)).catch(() => {})
  }
})
</script>

<template>
  <div class="rail">
    <!-- 品牌 -->
    <div class="rail-head">
      <div class="rail-brand">
        <span class="rail-logo"><SvgIcon icon="ai" class="text-16px" /></span>
        <div class="rail-brand-text">
          <strong>数智员工</strong>
          <span>排产 · 产能 · 进度</span>
        </div>
      </div>
      <NTooltip placement="bottom">
        <template #trigger>
          <button class="wb-icon-btn" aria-label="收起左栏" @click="emit('close')">
            <SvgIcon icon="panelLeftClose" class="text-15px" />
          </button>
        </template>
        收起左栏
      </NTooltip>
    </div>

    <!-- 主操作 -->
    <div class="rail-nav">
      <button class="rail-item strong" @click="emit('new')">
        <SvgIcon icon="plus" class="text-16px" />
        <span>新建会话</span>
        <span class="rail-kbd"><kbd>Ctrl</kbd><kbd>N</kbd></span>
      </button>
      <button class="rail-item" :class="{ on: props.view === 'automations' }" @click="emit('open-automations')">
        <SvgIcon icon="repeat" class="text-16px" />
        <span>自动巡检</span>
      </button>
      <button class="rail-item" :class="{ on: props.view === 'skills' }" @click="emit('open-skills')">
        <SvgIcon icon="bolt" class="text-16px" />
        <span>技能库</span>
      </button>
    </div>

    <!-- 会话 -->
    <div class="rail-section">
      <div class="wb-section-label">
        <span>会话</span>
        <NTooltip placement="top">
          <template #trigger>
            <button class="wb-icon-btn mini" :class="{ on: searching }" aria-label="搜索会话" @click="toggleSearch">
              <SvgIcon icon="search" class="text-13px" />
            </button>
          </template>
          搜索会话
        </NTooltip>
      </div>
      <NInput v-if="searching" v-model:value="search" size="small" clearable placeholder="搜索标题或内容" class="rail-search">
        <template #prefix><SvgIcon icon="search" class="text-13px" /></template>
      </NInput>

      <div class="rail-list">
        <template v-if="chat.sessionsLoading && !chat.sessions.length">
          <div v-for="i in 3" :key="i" class="skeleton" style="height: 38px; margin-bottom: 4px"></div>
        </template>
        <div v-else-if="!groups.length" class="rail-none">
          {{ search ? '没有匹配的会话' : '还没有会话，问一句就有了。' }}
        </div>
        <template v-for="g in groups" :key="g.label">
          <div class="rail-group">{{ g.label }}</div>
          <button
            v-for="s in g.items"
            :key="s.id"
            class="rail-session"
            :class="{ on: s.id === chat.chatId }"
            @click="emit('open-session', s.id)"
          >
            <span class="rail-session-main">
              <span class="rail-session-title">{{ s.title || '未命名会话' }}</span>
              <span class="rail-session-sub">
                {{ timeOf(s.updated_at) }} · {{ s.messages }} 条<template v-if="s.engine"> · {{ engineLabel(s.engine) }}</template>
              </span>
            </span>
            <NTooltip placement="top">
              <template #trigger>
                <span
                  class="rail-session-del"
                  role="button"
                  tabindex="0"
                  aria-label="删除会话"
                  @click.stop="chat.removeSession(s.id)"
                >
                  <SvgIcon icon="trash" class="text-13px" />
                </span>
              </template>
              删除会话
            </NTooltip>
          </button>
        </template>
      </div>
    </div>

    <!-- 能力 -->
    <div class="rail-section">
      <div class="wb-section-label"><span>能力</span></div>
      <button class="rail-item" :class="{ on: toolsOpen }" @click="toggleTools">
        <SvgIcon icon="tool" class="text-16px" />
        <span>工具箱</span>
        <em class="rail-count">{{ tools.length || 15 }}</em>
      </button>

      <div v-if="toolsOpen" class="rail-tools">
        <div v-if="toolsLoading" class="rail-none">加载中…</div>
        <template v-else>
          <div v-for="g in toolGroups" :key="g.category" class="rail-tool-group">
            <div class="rail-tool-cat"><SvgIcon :icon="g.icon" class="text-12px" />{{ g.category }}</div>
            <NTooltip v-for="t in g.items" :key="t.name" placement="top">
              <template #trigger>
                <button
                  class="rail-tool"
                  :class="{ locked: WRITE_TOOLS.has(t.name) && chat.mode === 'read', off: !t.enabled }"
                  @click="useTool(t)"
                >
                  <span class="rail-tool-name">{{ toolLabel(t.name) }}</span>
                  <em v-if="WRITE_TOOLS.has(t.name)" class="rail-tool-write">写</em>
                  <SvgIcon v-if="WRITE_TOOLS.has(t.name) && chat.mode === 'read'" icon="lock" class="text-11px" />
                </button>
              </template>
              {{ t.description }}
            </NTooltip>
          </div>
          <div class="rail-tool-hint">点一下把示例指令填进输入框</div>
        </template>
      </div>
    </div>

    <div class="rail-spacer"></div>

    <!-- 开始使用 -->
    <div v-if="!onboarding.hidden" class="rail-onboard">
      <div class="rail-onboard-head">
        <span>开始使用 {{ doneCount }}/{{ ONBOARD.length }}</span>
        <NTooltip placement="top">
          <template #trigger>
            <button class="wb-icon-btn mini" aria-label="不再显示" @click="onboarding.hidden = true">
              <SvgIcon icon="close" class="text-12px" />
            </button>
          </template>
          不再显示
        </NTooltip>
      </div>
      <div class="rail-onboard-list">
        <div v-for="o in ONBOARD" :key="o.key" class="rail-onboard-item" :class="{ done: onboarding.done[o.key] }">
          <span class="rail-onboard-ico">
            <SvgIcon :icon="onboarding.done[o.key] ? 'checkCircle' : 'square'" class="text-14px" />
          </span>
          <div class="rail-onboard-text">
            <strong>{{ o.title }}</strong>
            <span>{{ o.desc }}</span>
            <button v-if="o.action" class="rail-onboard-btn" @click="onboardAction(o.key)">{{ o.action }}</button>
          </div>
        </div>
      </div>
      <button class="rail-onboard-hide" @click="onboarding.hidden = true">不再显示</button>
    </div>

    <!-- 底部入口 -->
    <div class="rail-foot">
      <button v-if="auth.isAdmin" class="rail-item" @click="router.push('/ai')">
        <SvgIcon icon="settings" class="text-16px" /><span>AI 配置</span>
      </button>
      <button class="rail-item" @click="router.push('/dashboard')">
        <SvgIcon icon="dashboard" class="text-16px" /><span>排产看板</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.rail { flex: 1; min-height: 0; display: flex; flex-direction: column; padding: 10px 10px 8px; gap: 2px; }

.rail-head { display: flex; align-items: center; justify-content: space-between; padding: 2px 4px 10px; }
.rail-brand { display: flex; align-items: center; gap: 10px; min-width: 0; }
.rail-logo {
  width: 30px; height: 30px; flex: none; border-radius: 9px; display: grid; place-items: center; color: #fff;
  background: linear-gradient(135deg, var(--accent), var(--accent-soft));
  box-shadow: 0 4px 12px var(--accent-ring), inset 0 1px 0 rgba(255, 255, 255, 0.25);
}
.rail-brand-text { display: flex; flex-direction: column; line-height: 1.25; min-width: 0; }
.rail-brand-text strong { font-size: 13px; font-weight: 650; color: var(--text-bright); }
.rail-brand-text span { font-size: 10px; color: var(--text-4); }

.rail-nav { display: flex; flex-direction: column; gap: 2px; margin-bottom: 10px; }

.rail-item {
  display: flex; align-items: center; gap: 9px; width: 100%; height: 32px; padding: 0 9px;
  border: 1px solid transparent; border-radius: 8px; background: transparent;
  color: var(--text-2); font: inherit; font-size: 12.5px; text-align: left; cursor: pointer;
  transition: background 0.14s ease, color 0.14s ease, border-color 0.14s ease;
}
.rail-item span { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.rail-item :deep(svg) { color: var(--text-3); transition: color 0.14s ease; }
.rail-item:hover { background: var(--hover); color: var(--text-bright); }
.rail-item:hover :deep(svg) { color: var(--accent); }
.rail-item.on {
  background: var(--panel); color: var(--text-bright); font-weight: 600;
  border-color: var(--line-soft); box-shadow: var(--shadow-xs);
}
.rail-item.on :deep(svg) { color: var(--accent); }
.rail-item.strong { color: var(--text-bright); font-weight: 600; }
.rail-kbd { flex: none; display: inline-flex; gap: 3px; }
.rail-kbd kbd {
  font-family: var(--mono); font-size: 9.5px; line-height: 1; padding: 3px 5px; border-radius: 5px;
  color: var(--text-4); background: var(--panel); border: 1px solid var(--line-soft);
}
.rail-count {
  flex: none; font-style: normal; font-size: 10px; font-weight: 600; color: var(--text-4);
  min-width: 18px; text-align: center; padding: 1px 6px; border-radius: 999px;
  background: var(--panel); border: 1px solid var(--line-soft); font-variant-numeric: tabular-nums;
}

.rail-section { display: flex; flex-direction: column; min-height: 0; margin-bottom: 8px; }
.rail-section:first-of-type { flex: 0 1 auto; max-height: 46%; }

.rail-search { margin: 2px 0 6px; }

.rail-list { flex: 1; min-height: 0; overflow-y: auto; display: flex; flex-direction: column; gap: 1px; margin: 0 -4px; padding: 0 4px; }
.rail-list::-webkit-scrollbar { width: 0; }
.rail-group { font-size: 10px; color: var(--text-4); padding: 8px 8px 3px; letter-spacing: 0.4px; }
.rail-none { font-size: 11.5px; color: var(--text-4); padding: 10px 8px; line-height: 1.6; }

.rail-session {
  display: flex; align-items: center; gap: 6px; width: 100%; padding: 6px 8px;
  border: 1px solid transparent; border-radius: 8px; background: transparent;
  color: var(--text-2); font: inherit; text-align: left; cursor: pointer;
  transition: background 0.14s ease, color 0.14s ease, border-color 0.14s ease;
}
.rail-session:hover { background: var(--hover); color: var(--text-bright); }
.rail-session.on { background: var(--panel); border-color: var(--line-soft); box-shadow: var(--shadow-xs); color: var(--text-bright); }
.rail-session-main { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.rail-session-title { font-size: 12.5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.rail-session-sub { font-size: 10px; color: var(--text-4); font-variant-numeric: tabular-nums; }
.rail-session-del {
  flex: none; width: 22px; height: 22px; border-radius: 6px; display: grid; place-items: center;
  color: var(--text-4); opacity: 0; transition: opacity 0.14s ease, color 0.14s ease, background 0.14s ease;
}
.rail-session:hover .rail-session-del { opacity: 1; }
.rail-session-del:hover { color: var(--bad); background: color-mix(in srgb, var(--bad) 12%, transparent); }

/* 工具箱 */
.rail-tools {
  margin: 4px 0 0 12px; padding-left: 10px; border-left: 1px solid var(--line);
  display: flex; flex-direction: column; gap: 6px; max-height: 34vh; overflow-y: auto;
}
.rail-tools::-webkit-scrollbar { width: 0; }
.rail-tool-group { display: flex; flex-direction: column; gap: 1px; }
.rail-tool-cat {
  display: flex; align-items: center; gap: 5px; font-size: 10px; color: var(--text-4);
  padding: 3px 6px 2px; letter-spacing: 0.3px;
}
.rail-tool {
  display: flex; align-items: center; gap: 6px; width: 100%; height: 27px; padding: 0 7px;
  border: none; border-radius: 7px; background: transparent; color: var(--text-2);
  font: inherit; font-size: 12px; text-align: left; cursor: pointer;
  transition: background 0.14s ease, color 0.14s ease;
}
.rail-tool:hover { background: var(--hover); color: var(--accent); }
.rail-tool-name { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.rail-tool-write {
  flex: none; font-style: normal; font-size: 9px; font-weight: 600; line-height: 1; padding: 2px 4px; border-radius: 4px;
  color: var(--warn-soft); background: color-mix(in srgb, var(--warn) 14%, transparent);
}
.rail-tool.locked { color: var(--text-4); }
.rail-tool.locked .rail-tool-write { opacity: 0.6; }
.rail-tool.locked :deep(svg) { color: var(--text-4); }
.rail-tool.off { opacity: 0.45; text-decoration: line-through; }
.rail-tool-hint { font-size: 10px; color: var(--text-4); padding: 2px 6px 4px; }

.rail-spacer { flex: 1; min-height: 6px; }

/* 开始使用 */
.rail-onboard {
  flex: none; margin: 0 2px 8px; padding: 10px 10px 8px; border-radius: 12px;
  background: var(--panel); border: 1px solid var(--line); box-shadow: var(--shadow-xs);
}
.rail-onboard-head {
  display: flex; align-items: center; justify-content: space-between;
  font-size: 11.5px; font-weight: 600; color: var(--text-bright); margin-bottom: 6px;
}
.rail-onboard-list { display: flex; flex-direction: column; gap: 2px; max-height: 30vh; overflow-y: auto; }
.rail-onboard-list::-webkit-scrollbar { width: 0; }
.rail-onboard-item { display: flex; align-items: flex-start; gap: 8px; padding: 5px 2px; }
.rail-onboard-ico { flex: none; margin-top: 1px; color: var(--text-4); display: inline-flex; }
.rail-onboard-item.done .rail-onboard-ico { color: var(--ok); }
.rail-onboard-text { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.rail-onboard-text strong { font-size: 12px; font-weight: 600; color: var(--text-bright); }
.rail-onboard-text span { font-size: 11px; line-height: 1.55; color: var(--text-3); }
.rail-onboard-item.done .rail-onboard-text strong { color: var(--text-3); }
.rail-onboard-btn {
  align-self: flex-start; margin-top: 3px; padding: 3px 9px; border-radius: 7px; cursor: pointer;
  border: 1px solid var(--line); background: var(--deep); color: var(--text-3); font: inherit; font-size: 11px;
  transition: color 0.14s ease, border-color 0.14s ease, background 0.14s ease;
}
.rail-onboard-btn:hover { color: var(--accent); border-color: var(--accent-ring); background: var(--accent-wash); }
.rail-onboard-hide {
  display: block; margin: 6px auto 0; border: none; background: transparent; cursor: pointer;
  color: var(--text-4); font: inherit; font-size: 10.5px;
}
.rail-onboard-hide:hover { color: var(--text-2); }

.rail-foot { flex: none; display: flex; flex-direction: column; gap: 2px; padding-top: 6px; border-top: 1px solid var(--line); }

.wb-icon-btn.mini { width: 22px; height: 22px; border-radius: 6px; }
</style>
