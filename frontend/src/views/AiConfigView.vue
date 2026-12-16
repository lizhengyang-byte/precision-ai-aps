<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api, apiError } from '../api'
import { useAuthStore } from '../stores/auth'
import { toast } from '../toast'
import type { AgentTool, AiConfig } from '../types'
import Pill from '../components/Pill.vue'
import AppIcon from '../components/common/AppIcon.vue'
import ToggleSwitch from '../components/common/ToggleSwitch.vue'

const auth = useAuthStore()

const cfg = ref<AiConfig | null>(null)
const tools = ref<AgentTool[]>([])

const saving = ref(false)
const testing = ref(false)
const testResult = ref('')
const testOk = ref<boolean | null>(null)
const exportResult = ref('')

const chatMsg = ref('')
const chatLoading = ref(false)
const chatReply = ref('')
const chatSessionId = ref<string | null>(null)

const llmReady = ref(false)

const toolToggle = ref<Record<string, boolean>>({})

async function load() {
  const [c, t] = await Promise.all([api.aiConfig(), api.agentTools()])
  cfg.value = c.data
  tools.value = t.data
  llmReady.value = !!c.data.llm.api_key_set
  toolToggle.value = {}
  for (const tool of t.data) toolToggle.value[tool.name] = tool.enabled
}

async function save() {
  if (!cfg.value) return
  saving.value = true
  try {
    const c = cfg.value
    const payload: Record<string, any> = {
      llm: {
        base_url: c.llm.base_url,
        model: c.llm.model,
        temperature: Number(c.llm.temperature),
        timeout: Number(c.llm.timeout),
      },
      agent: {
        enabled: c.agent.enabled,
        max_rounds: Number(c.agent.max_rounds),
        system_prompt: c.agent.system_prompt,
      },
      opencode: { enabled: c.opencode.enabled, command: c.opencode.command },
      tools: toolToggle.value,
    }
    // 仅当用户输入了新的 api_key 时才提交，避免把打码值写回
    const key = c.llm.api_key
    if (key && !key.includes('****')) payload.llm.api_key = key
    await api.saveAiConfig(payload)
    toast('配置已保存', 'success')
    await load()
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    saving.value = false
  }
}

async function testConn() {
  testing.value = true
  testResult.value = ''
  testOk.value = null
  try {
    const { data } = await api.testAiConfig()
    testResult.value = `连接成功（模型 ${data.model}）：${data.reply}`
    testOk.value = true
  } catch (e) {
    testResult.value = `连接失败：${apiError(e)}`
    testOk.value = false
  } finally {
    testing.value = false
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

async function exportOpencode() {
  try {
    const { data } = await api.agentOpencodeExport()
    exportResult.value = `已生成 opencode.json 与 AGENTS.md。运行前请设置 APS_LLM_API_KEY / APS_LLM_BASE_URL / APS_LLM_MODEL。`
    toast('opencode 配置已生成', 'success')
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
</script>

<template>
  <div class="aicfg">
    <!-- LLM 大模型 -->
    <section class="card reveal" style="--i: 0">
      <div class="card-head">
        <h2>大模型接入</h2>
        <span class="card-title-sub">OpenAI 兼容接口（DeepSeek / 火山方舟 / OpenAI 等）</span>
        <Pill :tone="llmReady ? 'ok' : 'mute'">{{ llmReady ? '已配置密钥' : '未配置密钥' }}</Pill>
      </div>
      <div class="cfg-body">
        <div class="grid2">
          <div class="field span2">
            <label>Base URL</label>
            <input v-model="cfg!.llm.base_url" class="input" placeholder="https://api.deepseek.com" />
          </div>
          <div class="field">
            <label>API Key</label>
            <input
              v-model="cfg!.llm.api_key"
              type="password"
              class="input"
              :placeholder="llmReady ? `已配置（${cfg!.llm.api_key}），留空保持不变` : 'sk-...'"
            />
          </div>
          <div class="field">
            <label>模型</label>
            <input v-model="cfg!.llm.model" class="input" placeholder="deepseek-chat" />
          </div>
          <div class="field">
            <label>温度 temperature · <b>{{ Number(cfg!.llm.temperature).toFixed(1) }}</b></label>
            <input v-model.number="cfg!.llm.temperature" type="range" min="0" max="2" step="0.1" class="range" />
          </div>
          <div class="field">
            <label>超时（秒）</label>
            <input v-model.number="cfg!.llm.timeout" type="number" step="1" min="5" class="input" />
          </div>
        </div>
        <div class="row">
          <button class="btn" :disabled="testing" @click="testConn">
            <span v-if="testing" class="spin"></span>
            <AppIcon v-else name="activity" :size="14" />{{ testing ? '测试中…' : '测试连接' }}
          </button>
          <transition name="fade">
            <span v-if="testResult" class="test-result" :class="testOk ? 'ok' : 'bad'">
              <AppIcon :name="testOk ? 'checkCircle' : 'alert'" :size="14" />{{ testResult }}
            </span>
          </transition>
        </div>
      </div>
    </section>

    <!-- 数智员工（Agent） -->
    <section class="card reveal" style="--i: 1">
      <div class="card-head">
        <h2>数智员工 · 智能体</h2>
        <span class="card-title-sub">opencode 驱动（替代原生智能体循环）</span>
      </div>
      <div class="cfg-body">
        <div class="grid2">
          <div class="field">
            <label>最大工具轮次</label>
            <input v-model.number="cfg!.agent.max_rounds" type="number" step="1" min="1" max="20" class="input" />
          </div>
          <div class="field">
            <label>启用本地智能体</label>
            <div class="switch-row">
              <ToggleSwitch v-model="cfg!.agent.enabled" label="允许自动排产/报工/登记异常" />
              <span>允许自动排产 / 报工 / 登记异常</span>
            </div>
          </div>
        </div>
        <div class="field">
          <label>人设（System Prompt，留空用默认）</label>
          <textarea v-model="cfg!.agent.system_prompt" class="input" rows="3" placeholder="你是精密加工车间的数智排产员工……"></textarea>
        </div>

        <div class="chat">
          <div class="field">
            <label>试运行（向数智员工提问）</label>
            <div class="chat-row">
              <input v-model="chatMsg" class="input" placeholder="例如：现在最该担心哪张订单？帮我排一次产" @keyup.enter="runChat" />
              <button class="btn primary" :disabled="chatLoading" @click="runChat">
                <span v-if="chatLoading" class="spin"></span>
                <AppIcon v-else name="send" :size="14" />{{ chatLoading ? '思考中…' : '发送' }}
              </button>
            </div>
          </div>
          <transition name="fade">
            <div v-if="chatReply" class="chat-reply">
              <div class="reply-head"><AppIcon name="ai" :size="14" />数智员工</div>
              {{ chatReply }}
            </div>
          </transition>
        </div>
      </div>
    </section>

    <!-- 工具开关 -->
    <section class="card reveal" style="--i: 2">
      <div class="card-head">
        <h2>工具开关</h2>
        <span class="card-title-sub">控制数智员工可调用的能力</span>
        <Pill :tone="enabledCount ? 'info' : 'mute'">已启用 {{ enabledCount }}/{{ tools.length }}</Pill>
      </div>
      <div class="tools">
        <div v-for="[cat, list] in toolGroups" :key="cat" class="tool-group">
          <div class="tool-group-head">
            <span class="chip">{{ cat }}</span>
            <span class="group-count">{{ list.length }} 个</span>
            <button class="link-btn" @click="setGroup(cat, true)">全开</button>
            <button class="link-btn" @click="setGroup(cat, false)">全关</button>
          </div>
          <label v-for="t in list" :key="t.name" class="tool-row" :class="{ off: !toolToggle[t.name] }">
            <ToggleSwitch v-model="toolToggle[t.name]" :label="t.name" />
            <span class="tool-meta">
              <b>{{ t.name }}</b>
              <span class="tool-desc">{{ t.description }}</span>
            </span>
            <span class="tool-side">
              <Pill :tone="t.read_only ? 'mute' : 'warn'">{{ t.read_only ? '只读' : '写' }}</Pill>
            </span>
          </label>
        </div>
      </div>
    </section>

    <!-- opencode 落地 -->
    <section class="card reveal" style="--i: 3">
      <div class="card-head"><h2>opencode 落地</h2><span class="card-title-sub">以开源 opencode 作为 AI agent 运行载体</span></div>
      <div class="cfg-body">
        <div class="grid2">
          <div class="field">
            <label>opencode 可执行文件</label>
            <input v-model="cfg!.opencode.command" class="input" placeholder="opencode" />
          </div>
          <div class="field">
            <label>启用 opencode</label>
            <div class="switch-row">
              <ToggleSwitch v-model="cfg!.opencode.enabled" label="允许通过 opencode 运行数智员工" />
              <span>允许通过 opencode 运行数智员工</span>
            </div>
          </div>
        </div>
        <div class="row">
          <button class="btn primary" @click="exportOpencode"><AppIcon name="download" :size="14" />生成 opencode.json + AGENTS.md</button>
          <span v-if="exportResult" class="test-result ok">{{ exportResult }}</span>
        </div>
        <p class="hint">
          生成后在本目录运行 <code>opencode run --auto "帮我排一次产"</code>，需先设置环境变量
          <code>APS_LLM_API_KEY</code> / <code>APS_LLM_BASE_URL</code> / <code>APS_LLM_MODEL</code>。
          CLI 一键启动：<code>python -m app.cli agent opencode "…"</code>。
        </p>
      </div>
    </section>

    <div class="save-bar">
      <button class="btn primary" :disabled="saving" @click="save">
        <span v-if="saving" class="spin"></span>
        <AppIcon v-else name="check" :size="14" />{{ saving ? '保存中…' : '保存全部配置' }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.aicfg { display: flex; flex-direction: column; gap: 16px; }
.cfg-body { padding: 14px 18px 18px; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.span2 { grid-column: span 2; }
.row { display: flex; align-items: center; gap: 12px; margin-top: 14px; flex-wrap: wrap; }
.test-result { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; color: var(--text-3); }
.test-result.ok { color: var(--ok-soft); }
.test-result.bad { color: var(--bad-soft); }

.switch-row { display: flex; align-items: center; gap: 10px; min-height: 36px; font-size: 12px; color: var(--text-3); }
.range {
  width: 100%; height: 36px; accent-color: var(--accent); cursor: pointer; background: transparent;
}
.field label b { color: var(--accent); font-variant-numeric: tabular-nums; }

.chat { margin-top: 14px; }
.chat-row { display: flex; gap: 10px; }
.chat-row .input { flex: 1; }
.chat-reply {
  margin-top: 12px; padding: 12px 14px; border-radius: 11px; font-size: 13px; line-height: 1.75;
  background: var(--deep); border: 1px solid var(--line-soft); color: var(--text-bright); white-space: pre-wrap;
}
.reply-head { display: flex; align-items: center; gap: 6px; font-size: 11px; font-weight: 600; color: var(--accent); margin-bottom: 6px; }

.tools { padding: 6px 12px 12px; display: flex; flex-direction: column; gap: 6px; }
.tool-group { border: 1px solid var(--line-soft); border-radius: 11px; overflow: hidden; background: color-mix(in srgb, var(--deep) 45%, transparent); }
.tool-group-head { display: flex; align-items: center; gap: 9px; padding: 8px 12px; border-bottom: 1px solid var(--line-soft); }
.group-count { font-size: 11px; color: var(--text-4); margin-right: auto; }
.link-btn {
  font: inherit; font-size: 11px; padding: 2px 8px; border-radius: 6px; cursor: pointer;
  border: 1px solid var(--line); background: transparent; color: var(--text-3);
  transition: color 0.15s ease, border-color 0.15s ease, background 0.15s ease;
}
.link-btn:hover { color: var(--accent); border-color: var(--accent); background: var(--accent-wash); }
.tool-row {
  display: flex; align-items: center; gap: 12px; padding: 9px 12px; cursor: pointer;
  transition: background 0.15s ease, opacity 0.2s ease;
}
.tool-row:hover { background: var(--accent-wash); }
.tool-row.off .tool-meta { opacity: 0.5; }
.tool-meta { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px; transition: opacity 0.2s ease; }
.tool-meta b { color: var(--text-bright); font-size: 13px; font-family: var(--mono); font-weight: 600; }
.tool-desc { color: var(--text-4); font-size: 11px; }
.tool-side { display: flex; gap: 6px; flex: none; }

.hint { margin-top: 14px; font-size: 12px; color: var(--text-4); line-height: 1.8; }
.hint code { color: var(--code); background: var(--deep); padding: 1px 6px; border-radius: 5px; font-family: var(--mono); font-size: 11.5px; }

.save-bar {
  position: sticky; bottom: 0; z-index: 10; display: flex; justify-content: flex-end;
  padding: 12px 0 4px;
  background: linear-gradient(180deg, transparent, var(--bg) 40%);
}
.save-bar .btn { min-width: 150px; justify-content: center; }

@media (max-width: 900px) {
  .grid2 { grid-template-columns: 1fr; }
  .span2 { grid-column: span 1; }
}
</style>
