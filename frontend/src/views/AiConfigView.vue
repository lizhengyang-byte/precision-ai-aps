<script setup lang="ts">
import { computed, h, onMounted, ref } from 'vue'
import { api, apiError } from '../api'
import { useAuthStore } from '@/store/modules/auth'
import { toast } from '../toast'
import type { AgentTool, AiConfig, AiSource } from '../types'
import { NButton, NPopconfirm, NTag } from 'naive-ui'

const auth = useAuthStore()

const cfg = ref<AiConfig | null>(null)
const tools = ref<AgentTool[]>([])

const saving = ref(false)
const testing = ref('')
const testResult = ref('')
const testOk = ref<boolean | null>(null)
const exportResult = ref('')

const chatMsg = ref('')
const chatLoading = ref(false)
const chatReply = ref('')
const chatSessionId = ref<string | null>(null)

const toolToggle = ref<Record<string, boolean>>({})

// ---- API 源与路由 ----
const sources = ref<AiSource[]>([])
const routing = ref({ active: '', fallback: [] as string[], failover: true })
const draft = ref<AiSource | null>(null)
const draftKey = ref('')
const draftError = ref('')
const committing = ref(false)

const activeSource = computed(() => sources.value.find((s) => s.id === routing.value.active) || null)
const routeOrder = computed(() => {
  const byId = new Map(sources.value.map((s) => [s.id, s]))
  const ids = [routing.value.active, ...routing.value.fallback, ...sources.value.map((s) => s.id)]
  const seen = new Set<string>()
  const out: AiSource[] = []
  for (const id of ids) {
    const src = byId.get(id)
    if (!src || seen.has(id) || !src.enabled || !src.api_key_set) continue
    seen.add(id)
    out.push(src)
    if (!routing.value.failover) break
  }
  return out
})

async function load() {
  const [c, t] = await Promise.all([api.aiConfig(), api.agentTools()])
  cfg.value = c.data
  tools.value = t.data
  sources.value = c.data.sources || []
  routing.value = {
    active: c.data.routing?.active || '',
    fallback: c.data.routing?.fallback || [],
    failover: c.data.routing?.failover !== false,
  }
  toolToggle.value = {}
  for (const tool of t.data) toolToggle.value[tool.name] = tool.enabled
}

async function saveSources() {
  committing.value = true
  try {
    const { data } = await api.saveAiConfig({ sources: sources.value, routing: routing.value })
    sources.value = data.sources || []
    routing.value = {
      active: data.routing?.active || '',
      fallback: data.routing?.fallback || [],
      failover: data.routing?.failover !== false,
    }
    return true
  } catch (e) {
    toast(apiError(e), 'error')
    return false
  } finally {
    committing.value = false
  }
}

function newDraft() {
  draftError.value = ''
  draftKey.value = ''
  draft.value = {
    id: '',
    name: '',
    base_url: '',
    api_key: '',
    model: '',
    temperature: 0.2,
    timeout: 60,
    enabled: true,
  }
}

function editSource(src: AiSource) {
  draftError.value = ''
  draftKey.value = src.id
  draft.value = { ...src, api_key: '' } // 密钥留空表示不改
}

/** 「确定」：把输入写进列表并立即落盘 */
async function commitDraft() {
  const d = draft.value
  if (!d) return
  if (!d.name.trim()) return (draftError.value = '请填写名称')
  if (!d.base_url.trim()) return (draftError.value = '请填写 Base URL')
  if (!d.model.trim()) return (draftError.value = '请填写模型')
  if (!draftKey.value && !d.api_key.trim()) return (draftError.value = '新增源需要 API Key')
  draftError.value = ''

  const item: AiSource = {
    ...d,
    id: draftKey.value || `src-${Math.random().toString(36).slice(2, 10)}`,
    name: d.name.trim(),
    base_url: d.base_url.trim().replace(/\/+$/, ''),
    model: d.model.trim(),
    api_key: d.api_key.trim(),
  }
  const idx = sources.value.findIndex((s) => s.id === item.id)
  const before = sources.value.slice()
  if (idx >= 0) {
    const old = sources.value[idx]
    sources.value.splice(idx, 1, {
      ...item,
      // 留空 / 打码的密钥沿用原值，避免把打码串写回去
      api_key: item.api_key && !item.api_key.includes('****') ? item.api_key : old.api_key,
      api_key_set: old.api_key_set || !!item.api_key,
    })
  } else {
    sources.value.push(item)
    if (!routing.value.active) routing.value.active = item.id
  }
  if (await saveSources()) {
    draft.value = null
    toast(idx >= 0 ? 'API 源已更新' : 'API 源已添加', 'success')
  } else {
    sources.value = before
  }
}

async function removeSource(src: AiSource) {
  const before = sources.value.slice()
  sources.value = sources.value.filter((s) => s.id !== src.id)
  routing.value.fallback = routing.value.fallback.filter((id) => id !== src.id)
  if (routing.value.active === src.id) routing.value.active = sources.value[0]?.id || ''
  if (await saveSources()) toast('API 源已删除', 'success')
  else sources.value = before
}

async function setActive(src: AiSource) {
  try {
    const { data } = await api.activateSource(src.id)
    sources.value = data.sources || []
    routing.value = {
      active: data.routing?.active || '',
      fallback: data.routing?.fallback || [],
      failover: data.routing?.failover !== false,
    }
    toast(`当前主用：${src.name}`, 'success')
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

async function toggleFallback(src: AiSource) {
  const list = routing.value.fallback.slice()
  const i = list.indexOf(src.id)
  if (i >= 0) list.splice(i, 1)
  else list.push(src.id)
  routing.value.fallback = list
  await saveSources()
}

async function toggleFailover(on: boolean) {
  routing.value.failover = on
  await saveSources()
}

async function testSource(src?: AiSource) {
  const d = draft.value
  const payload: Record<string, any> = {}
  if (src) {
    payload.source_id = src.id
    testing.value = src.id
  } else if (d) {
    payload.base_url = d.base_url
    payload.api_key = d.api_key
    payload.model = d.model
    payload.name = d.name || '未保存的源'
    testing.value = 'draft'
  } else {
    testing.value = 'active'
  }
  testResult.value = ''
  testOk.value = null
  try {
    const { data } = await api.testAiConfig(payload)
    testResult.value = `连接成功（${data.source || '当前源'} · ${data.model}）：${data.reply}`
    testOk.value = true
  } catch (e) {
    testResult.value = `连接失败：${apiError(e)}`
    testOk.value = false
  } finally {
    testing.value = ''
  }
}

async function save() {
  if (!cfg.value) return
  saving.value = true
  try {
    const c = cfg.value
    const payload: Record<string, any> = {
      agent: {
        enabled: c.agent.enabled,
        max_rounds: Number(c.agent.max_rounds),
        system_prompt: c.agent.system_prompt,
      },
      opencode: { enabled: c.opencode.enabled, command: c.opencode.command },
      tools: toolToggle.value,
    }
    await api.saveAiConfig(payload)
    toast('配置已保存', 'success')
    await load()
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    saving.value = false
  }
}

async function runChat() {
  if (!chatMsg.value.trim()) return
  chatLoading.value = true
  chatReply.value = ''
  try {
    const { data } = await api.agentChat(chatMsg.value, chatSessionId.value)
    if (data.session_id) chatSessionId.value = data.session_id
    chatReply.value = data.reply || '(无回复)'
  } catch (e) {
    chatReply.value = `运行失败：${apiError(e)}`
  } finally {
    chatLoading.value = false
  }
}

async function exportEngine() {
  try {
    const { data } = await api.agentOpencodeExport()
    exportResult.value = `已生成引擎配置文件。运行前请设置 APS_LLM_API_KEY / APS_LLM_BASE_URL / APS_LLM_MODEL。`
    toast('引擎配置已生成', 'success')
    void data
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

/** 按分类分组工具，便于浏览 */
const toolGroups = computed(() => {
  const map = new Map<string, AgentTool[]>()
  for (const t of tools.value) {
    const list = map.get(t.category) || []
    list.push(t)
    map.set(t.category, list)
  }
  return [...map.entries()]
})
const enabledCount = computed(() => Object.values(toolToggle.value).filter(Boolean).length)

function setGroup(cat: string, on: boolean) {
  for (const t of tools.value) if (t.category === cat) toolToggle.value[t.name] = on
}

onMounted(load)

// ---- API 源列表（NDataTable 列定义，仅模板渲染辅助） ----
const tag = (text: string, type: 'default' | 'success' | 'info' | 'warning' | 'error' = 'default') =>
  h(NTag, { size: 'tiny', bordered: false, type }, { default: () => text })

const columns = [
  {
    title: '名称',
    key: 'name',
    render: (row: AiSource) =>
      h('div', { style: 'display:flex;align-items:center;gap:6px;flex-wrap:wrap;' }, [
        h('b', { style: 'font-size:13px;color:var(--text-bright);' }, row.name),
        row.id === routing.value.active ? tag('主用', 'success') : null,
        row.id !== routing.value.active && routing.value.fallback.includes(row.id) ? tag('备用', 'info') : null,
        !row.enabled ? tag('停用') : null,
        !row.api_key_set ? tag('无密钥', 'warning') : null,
      ]),
  },
  {
    title: 'Base URL',
    key: 'base_url',
    render: (row: AiSource) =>
      h('span', { style: 'font-family:var(--mono);font-size:12px;color:var(--text-3);' }, row.base_url),
  },
  {
    title: '模型',
    key: 'model',
    render: (row: AiSource) =>
      h('div', { style: 'display:flex;flex-direction:column;gap:2px;' }, [
        h('div', { style: 'font-size:12.5px;color:var(--text-2);' }, row.model),
        h(
          'div',
          { style: 'font-size:11px;color:var(--text-4);font-family:var(--mono);' },
          `温度 ${Number(row.temperature).toFixed(1)} · 超时 ${row.timeout}s`,
        ),
      ]),
  },
  {
    title: '启用',
    key: 'enabled',
    width: 80,
    render: (row: AiSource) => (row.enabled ? tag('启用', 'success') : tag('停用')),
  },
  {
    title: '操作',
    key: 'actions',
    width: 320,
    render: (row: AiSource) =>
      h('div', { style: 'display:flex;gap:4px;flex-wrap:wrap;' }, [
        row.id !== routing.value.active
          ? h(NButton, { size: 'tiny', quaternary: true, onClick: () => setActive(row) }, { default: () => '设为主用' })
          : null,
        row.id !== routing.value.active
          ? h(
              NButton,
              {
                size: 'tiny',
                quaternary: true,
                type: routing.value.fallback.includes(row.id) ? 'primary' : 'default',
                onClick: () => toggleFallback(row),
              },
              { default: () => (routing.value.fallback.includes(row.id) ? '取消备用' : '设为备用') },
            )
          : null,
        h(
          NButton,
          { size: 'tiny', quaternary: true, loading: testing.value === row.id, onClick: () => testSource(row) },
          { default: () => (testing.value === row.id ? '测试中…' : '测试') },
        ),
        h(NButton, { size: 'tiny', quaternary: true, onClick: () => editSource(row) }, { default: () => '编辑' }),
        h(
          NPopconfirm,
          { onPositiveClick: () => removeSource(row) },
          {
            trigger: () => h(NButton, { size: 'tiny', quaternary: true, type: 'error' }, { default: () => '删除' }),
            default: () => '删除该 API 源？',
          },
        ),
      ]),
  },
]
</script>

<template>
  <NSpace vertical :size="16" class="aicfg">
    <!-- API 源与路由 -->
    <NCard size="small">
      <template #header>
        <div class="card-head">
          <div class="card-head-main">
            <h2>API 源与路由</h2>
            <span class="card-title-sub">可配置多套大模型连接，一键切换主用，主用不可用时自动切备用</span>
          </div>
          <NTag size="small" :bordered="false" :type="routeOrder.length ? 'success' : 'default'">
            {{ routeOrder.length ? `可用 ${routeOrder.length} 个源` : '未配置密钥' }}
          </NTag>
        </div>
      </template>

      <NDataTable
        v-if="sources.length"
        :columns="columns"
        :data="sources"
        :row-key="(row) => row.id"
        size="small"
        :bordered="false"
      />
      <NEmpty v-else description="还没有 API 源，点下方「新增 API 源」" class="src-empty" />

      <div class="route-bar">
        <div class="route-order">
          <span class="route-label">调用顺序</span>
          <template v-if="routeOrder.length">
            <NTag v-for="(s, i) in routeOrder" :key="s.id" size="small" :bordered="false">
              <span class="route-num">{{ i + 1 }}</span>{{ s.name }}
            </NTag>
          </template>
          <span v-else class="route-none">暂无可用源</span>
        </div>
        <div class="route-failover">
          <NSwitch :value="routing.failover" @update:value="toggleFailover" />
          <span>主用不可用时自动切换到下一个源</span>
        </div>
      </div>

      <transition name="fade">
        <div v-if="testResult" class="test-result" :class="testOk ? 'ok' : 'bad'">
          <SvgIcon :icon="testOk ? 'checkCircle' : 'alert'" class="text-14px" />{{ testResult }}
        </div>
      </transition>

      <div class="add-row">
        <NButton @click="newDraft">
          <template #icon><SvgIcon icon="plus" class="text-14px" /></template>
          新增 API 源
        </NButton>
        <span class="hint-inline">填好后点「确定」写入并立即生效，无需再点保存。</span>
      </div>
    </NCard>

    <!-- 数智员工（Agent） -->
    <NCard v-if="cfg" size="small">
      <template #header>
        <div class="card-head">
          <div class="card-head-main">
            <h2>数智员工 · 智能体</h2>
            <span class="card-title-sub">工具调用循环 · 多轮会话 · 流式输出</span>
          </div>
        </div>
      </template>
      <div class="form-grid">
        <div class="form-field">
          <div class="f-label">最大工具轮次</div>
          <NInputNumber v-model:value="cfg!.agent.max_rounds" :min="1" :max="20" :step="1" class="w-full" />
        </div>
        <div class="form-field">
          <div class="f-label">启用本地智能体</div>
          <div class="switch-row">
            <NSwitch v-model:value="cfg!.agent.enabled" />
            <span>允许自动排产 / 报工 / 登记异常</span>
          </div>
        </div>
      </div>
      <div class="form-field mt">
        <div class="f-label">人设（System Prompt，留空用默认）</div>
        <NInput
          v-model:value="cfg!.agent.system_prompt"
          type="textarea"
          :rows="3"
          placeholder="你是精密加工车间的数智排产员工……"
        />
      </div>

      <div class="chat">
        <div class="f-label">试运行（向数智员工提问）</div>
        <div class="chat-row">
          <div class="chat-input">
            <NInput
              v-model:value="chatMsg"
              placeholder="例如：现在最该担心哪张订单？帮我排一次产"
              @keydown.enter="runChat"
            />
          </div>
          <NButton type="primary" :loading="chatLoading" @click="runChat">
            <template #icon><SvgIcon v-if="!chatLoading" icon="send" class="text-14px" /></template>
            {{ chatLoading ? '思考中…' : '发送' }}
          </NButton>
        </div>
        <transition name="fade">
          <div v-if="chatReply" class="chat-reply">
            <div class="reply-head"><SvgIcon icon="ai" class="text-14px" />数智员工</div>
            {{ chatReply }}
          </div>
        </transition>
      </div>
    </NCard>

    <!-- 工具开关 -->
    <NCard size="small">
      <template #header>
        <div class="card-head">
          <div class="card-head-main">
            <h2>工具开关</h2>
            <span class="card-title-sub">控制数智员工可调用的能力</span>
          </div>
          <NTag size="small" :bordered="false" :type="enabledCount ? 'info' : 'default'">
            已启用 {{ enabledCount }}/{{ tools.length }}
          </NTag>
        </div>
      </template>
      <div class="tools">
        <div v-for="[cat, list] in toolGroups" :key="cat" class="tool-group">
          <div class="tool-group-head">
            <NTag size="small" :bordered="false">{{ cat }}</NTag>
            <span class="group-count">{{ list.length }} 个</span>
            <NButton size="tiny" quaternary @click="setGroup(cat, true)">全开</NButton>
            <NButton size="tiny" quaternary @click="setGroup(cat, false)">全关</NButton>
          </div>
          <div v-for="t in list" :key="t.name" class="tool-row" :class="{ off: !toolToggle[t.name] }">
            <NSwitch v-model:value="toolToggle[t.name]" size="small" />
            <div class="tool-meta">
              <b>{{ t.name }}</b>
              <span class="tool-desc">{{ t.description }}</span>
            </div>
            <NTag size="small" :bordered="false" :type="t.read_only ? 'default' : 'warning'">
              {{ t.read_only ? '只读' : '写' }}
            </NTag>
          </div>
        </div>
      </div>
    </NCard>

    <!-- 扩展引擎 -->
    <NCard v-if="cfg" size="small">
      <template #header>
        <div class="card-head">
          <div class="card-head-main">
            <h2>扩展引擎</h2>
            <span class="card-title-sub">可选的外部智能体运行载体，支持多轮会话与工具权限自动放行</span>
          </div>
        </div>
      </template>
      <div class="form-grid">
        <div class="form-field">
          <div class="f-label">引擎可执行文件</div>
          <NInput v-model:value="cfg!.opencode.command" placeholder="引擎可执行文件名" />
        </div>
        <div class="form-field">
          <div class="f-label">启用扩展引擎</div>
          <div class="switch-row">
            <NSwitch v-model:value="cfg!.opencode.enabled" />
            <span>允许通过扩展引擎运行数智员工</span>
          </div>
        </div>
      </div>
      <div class="row">
        <NButton type="primary" @click="exportEngine">
          <template #icon><SvgIcon icon="download" class="text-14px" /></template>
          生成引擎配置
        </NButton>
        <span v-if="exportResult" class="test-result ok">{{ exportResult }}</span>
      </div>
      <p class="hint">
        生成后可在终端直接驱动排产内核，需先设置环境变量
        <code>APS_LLM_API_KEY</code> / <code>APS_LLM_BASE_URL</code> / <code>APS_LLM_MODEL</code>。
      </p>
    </NCard>

    <div class="save-bar">
      <NButton type="primary" :loading="saving" @click="save">
        <template #icon><SvgIcon v-if="!saving" icon="check" class="text-14px" /></template>
        {{ saving ? '保存中…' : '保存智能体与工具配置' }}
      </NButton>
    </div>
  </NSpace>

  <!-- 新增 / 编辑 API 源 -->
  <NModal
    :show="!!draft"
    preset="card"
    :title="draftKey ? '编辑 API 源' : '新增 API 源'"
    class="draft-modal"
    style="width: 560px; max-width: 92vw;"
    @update:show="(v: boolean) => (v || (draft = null))"
  >
    <template #default>
      <NForm v-if="draft" label-placement="left" :label-width="104" :show-feedback="false">
        <NFormItem label="名称">
          <NInput v-model:value="draft.name" placeholder="例如：火山方舟 / DeepSeek / 备用" />
        </NFormItem>
        <NFormItem label="模型">
          <NInput v-model:value="draft.model" placeholder="deepseek-chat" />
        </NFormItem>
        <NFormItem label="Base URL">
          <NInput v-model:value="draft.base_url" placeholder="https://api.deepseek.com" />
        </NFormItem>
        <NFormItem label="API Key">
          <NInput
            v-model:value="draft.api_key"
            type="password"
            show-password-on="click"
            :placeholder="draftKey ? '留空表示不修改' : 'sk-...'"
          />
        </NFormItem>
        <NFormItem label="超时（秒）">
          <NInputNumber v-model:value="draft.timeout" :min="5" :step="1" class="w-full" />
        </NFormItem>
        <NFormItem label="温度 temperature">
          <NInputNumber v-model:value="draft.temperature" :min="0" :max="2" :step="0.1" :precision="1" class="w-full" />
        </NFormItem>
        <NFormItem label="启用">
          <div class="switch-row">
            <NSwitch v-model:value="draft.enabled" />
            <span>参与路由</span>
          </div>
        </NFormItem>
      </NForm>
      <div v-if="draft && draftError" class="draft-error">
        <SvgIcon icon="alert" class="text-14px" />{{ draftError }}
      </div>
    </template>
    <template #footer>
      <div class="modal-footer">
        <NButton type="primary" :loading="committing" @click="commitDraft">
          <template #icon><SvgIcon v-if="!committing" icon="check" class="text-14px" /></template>
          确定
        </NButton>
        <NButton :loading="testing === 'draft'" @click="testSource()">
          <template #icon><SvgIcon v-if="testing !== 'draft'" icon="activity" class="text-14px" /></template>
          {{ testing === 'draft' ? '测试中…' : '测试连接' }}
        </NButton>
        <NButton quaternary @click="draft = null">取消</NButton>
      </div>
    </template>
  </NModal>
</template>

<style scoped>
.aicfg { width: 100%; }

.card-head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.card-head-main { flex: 1; min-width: 0; }
.card-head h2 {
  margin: 0; font-size: 15px; font-weight: 650; color: var(--text-bright);
  display: inline-flex; align-items: center; gap: 9px;
}
.card-head h2::before {
  content: ""; width: 3px; height: 14px; border-radius: 2px; flex: none;
  background: linear-gradient(180deg, var(--accent), var(--accent-soft));
}
.card-title-sub { display: block; margin-top: 2px; color: var(--text-4); font-size: 11px; }

.src-empty { padding: 22px 0; }

.f-label { font-size: 11px; font-weight: 600; color: var(--text-4); margin-bottom: 6px; }
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px 16px; }
.form-field { display: flex; flex-direction: column; min-width: 0; }
.form-field.mt { margin-top: 12px; }
.w-full { width: 100%; }
.switch-row { display: flex; align-items: center; gap: 10px; min-height: 34px; font-size: 12px; color: var(--text-3); }

.row { display: flex; align-items: center; gap: 12px; margin-top: 14px; flex-wrap: wrap; }
.test-result { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; color: var(--text-3); }
.test-result.ok { color: var(--ok-soft); }
.test-result.bad { color: var(--bad-soft); }

.route-bar {
  display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-top: 12px; padding: 10px 12px;
  border-radius: 11px; border: 1px dashed var(--line); background: color-mix(in srgb, var(--deep) 50%, transparent);
}
.route-order { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; flex: 1; min-width: 0; }
.route-label { font-size: 11px; color: var(--text-4); }
.route-num {
  font-style: normal; font-size: 10px; width: 15px; height: 15px; border-radius: 50%;
  display: inline-grid; place-items: center; background: var(--accent); color: #fff; margin-right: 4px;
}
.route-none { font-size: 11.5px; color: var(--text-4); }
.route-failover { display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--text-3); }

.add-row { display: flex; align-items: center; gap: 12px; margin-top: 14px; flex-wrap: wrap; }
.hint-inline { font-size: 11px; color: var(--text-4); }

.tools { display: flex; flex-direction: column; gap: 8px; }
.tool-group { border: 1px solid var(--line-soft); border-radius: 11px; overflow: hidden; background: color-mix(in srgb, var(--deep) 45%, transparent); }
.tool-group-head { display: flex; align-items: center; gap: 9px; padding: 8px 12px; border-bottom: 1px solid var(--line-soft); }
.group-count { font-size: 11px; color: var(--text-4); margin-right: auto; }
.tool-row { display: flex; align-items: center; gap: 12px; padding: 9px 12px; transition: background 0.15s ease, opacity 0.2s ease; }
.tool-row:hover { background: var(--accent-wash); }
.tool-row.off .tool-meta { opacity: 0.5; }
.tool-meta { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px; transition: opacity 0.2s ease; }
.tool-meta b { color: var(--text-bright); font-size: 13px; font-family: var(--mono); font-weight: 600; }
.tool-desc { color: var(--text-4); font-size: 11px; }

.chat { margin-top: 14px; }
.chat-row { display: flex; gap: 10px; align-items: flex-start; }
.chat-input { flex: 1; min-width: 0; }
.chat-reply {
  margin-top: 12px; padding: 12px 14px; border-radius: 11px; font-size: 13px; line-height: 1.75;
  background: var(--deep); border: 1px solid var(--line-soft); color: var(--text-bright); white-space: pre-wrap;
}
.reply-head { display: flex; align-items: center; gap: 6px; font-size: 11px; font-weight: 600; color: var(--accent); margin-bottom: 6px; }

.hint { margin-top: 14px; font-size: 12px; color: var(--text-4); line-height: 1.8; }
.hint code { color: var(--code); background: var(--deep); padding: 1px 6px; border-radius: 5px; font-family: var(--mono); font-size: 11.5px; }

.draft-error { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; color: var(--bad-soft); margin-top: 10px; }
.modal-footer { display: flex; justify-content: flex-end; gap: 8px; }

.save-bar {
  position: sticky; bottom: 0; z-index: 10; display: flex; justify-content: flex-end;
  padding: 12px 0 4px; background: linear-gradient(180deg, transparent, var(--bg) 40%);
}

@media (max-width: 900px) {
  .form-grid { grid-template-columns: 1fr; }
}
</style>
