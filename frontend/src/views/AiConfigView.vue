<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api, apiError } from '../api'
import { useAuthStore } from '../stores/auth'
import { toast } from '../toast'
import type { AgentTool, AiConfig } from '../types'
import Pill from '../components/Pill.vue'

const auth = useAuthStore()

const cfg = ref<AiConfig | null>(null)
const tools = ref<AgentTool[]>([])

const saving = ref(false)
const testing = ref(false)
const testResult = ref('')
const exportResult = ref('')

const chatMsg = ref('')
const chatLoading = ref(false)
const chatReply = ref('')
const chatTrace = ref<{ tool: string; args: Record<string, any> }[]>([])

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
  try {
    const { data } = await api.testAiConfig()
    testResult.value = `连接成功（模型 ${data.model}）：${data.reply}`
  } catch (e) {
    testResult.value = `连接失败：${apiError(e)}`
  } finally {
    testing.value = false
  }
}

async function runChat() {
  if (!chatMsg.value.trim()) return
  chatLoading.value = true
  chatReply.value = ''
  chatTrace.value = []
  try {
    const { data } = await api.agentRun(chatMsg.value)
    chatReply.value = data.reply || '(无回复)'
    chatTrace.value = (data.trace || []).map((s: any) => ({ tool: s.tool, args: s.args }))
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

onMounted(load)
</script>

<template>
  <div class="aicfg">
    <!-- LLM 大模型 -->
    <section class="card">
      <div class="card-head">
        <h2>大模型接入</h2>
        <span class="card-title-sub">OpenAI 兼容接口（DeepSeek / 火山方舟 / OpenAI 等）</span>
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
            <label>温度 temperature</label>
            <input v-model.number="cfg!.llm.temperature" type="number" step="0.1" min="0" max="2" class="input" />
          </div>
          <div class="field">
            <label>超时（秒）</label>
            <input v-model.number="cfg!.llm.timeout" type="number" step="1" min="5" class="input" />
          </div>
        </div>
        <div class="row">
          <Pill :tone="llmReady ? 'ok' : 'mute'">{{ llmReady ? '已配置密钥' : '未配置密钥' }}</Pill>
          <button class="btn" :disabled="testing" @click="testConn">{{ testing ? '测试中…' : '测试连接' }}</button>
          <span v-if="testResult" class="test-result">{{ testResult }}</span>
        </div>
      </div>
    </section>

    <!-- 数智员工（Agent） -->
    <section class="card">
      <div class="card-head">
        <h2>数智员工 · 智能体</h2>
        <span class="card-title-sub">本地智能体循环（OpenAI 工具调用，无需 opencode）</span>
      </div>
      <div class="cfg-body">
        <div class="grid2">
          <div class="field">
            <label>最大工具轮次</label>
            <input v-model.number="cfg!.agent.max_rounds" type="number" step="1" min="1" max="20" class="input" />
          </div>
          <div class="field">
            <label>启用本地智能体</label>
            <label class="chk"><input v-model="cfg!.agent.enabled" type="checkbox" /> 允许自动排产/报工/登记异常</label>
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
              <button class="btn primary" :disabled="chatLoading" @click="runChat">{{ chatLoading ? '思考中…' : '发送' }}</button>
            </div>
          </div>
          <div v-if="chatReply" class="chat-reply">{{ chatReply }}</div>
          <div v-if="chatTrace.length" class="chat-trace">
            <div v-for="(t, i) in chatTrace" :key="i" class="trace-line">
              <Pill tone="info">{{ t.tool }}</Pill>
              <code>{{ JSON.stringify(t.args) }}</code>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 工具开关 -->
    <section class="card">
      <div class="card-head"><h2>工具开关</h2><span class="card-title-sub">控制数智员工可调用的能力</span></div>
      <div class="tools">
        <label v-for="t in tools" :key="t.name" class="tool-row">
          <input v-model="toolToggle[t.name]" type="checkbox" />
          <span class="tool-meta">
            <b>{{ t.name }}</b>
            <span class="tool-desc">{{ t.description }}</span>
          </span>
          <span class="tool-side">
            <Pill :tone="t.read_only ? 'mute' : 'warn'">{{ t.read_only ? '只读' : '写' }}</Pill>
            <Pill tone="mute">{{ t.category }}</Pill>
          </span>
        </label>
      </div>
    </section>

    <!-- opencode 落地 -->
    <section class="card">
      <div class="card-head"><h2>opencode 落地</h2><span class="card-title-sub">以开源 opencode 作为 AI agent 运行载体</span></div>
      <div class="cfg-body">
        <div class="grid2">
          <div class="field">
            <label>opencode 可执行文件</label>
            <input v-model="cfg!.opencode.command" class="input" placeholder="opencode" />
          </div>
          <div class="field">
            <label>启用 opencode</label>
            <label class="chk"><input v-model="cfg!.opencode.enabled" type="checkbox" /> 允许通过 opencode 运行数智员工</label>
          </div>
        </div>
        <div class="row">
          <button class="btn primary" @click="exportOpencode">生成 opencode.json + AGENTS.md</button>
          <span v-if="exportResult" class="test-result">{{ exportResult }}</span>
        </div>
        <p class="hint">
          生成后在本目录运行 <code>opencode run --auto "帮我排一次产"</code>，需先设置环境变量
          <code>APS_LLM_API_KEY</code> / <code>APS_LLM_BASE_URL</code> / <code>APS_LLM_MODEL</code>。
          CLI 一键启动：<code>python -m app.cli agent opencode "…"</code>。
        </p>
      </div>
    </section>

    <div class="save-bar">
      <button class="btn primary" :disabled="saving" @click="save">{{ saving ? '保存中…' : '保存全部配置' }}</button>
    </div>
  </div>
</template>

<style scoped>
.aicfg { display: flex; flex-direction: column; gap: 16px; }
.cfg-body { padding: 14px 18px 18px; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.span2 { grid-column: span 2; }
.row { display: flex; align-items: center; gap: 12px; margin-top: 14px; flex-wrap: wrap; }
.test-result { color: var(--muted); font-size: 12px; }

.chk { display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--muted); cursor: pointer; }
.chk input { accent-color: var(--accent); }

.chat { margin-top: 14px; }
.chat-row { display: flex; gap: 10px; }
.chat-row .input { flex: 1; }
.chat-reply {
  margin-top: 12px; padding: 12px 14px; border-radius: 10px; font-size: 13px; line-height: 1.7;
  background: #0f1a2b; border: 1px solid var(--line-soft); color: #dbe7f7; white-space: pre-wrap;
}
.chat-trace { margin-top: 10px; display: flex; flex-direction: column; gap: 6px; }
.trace-line { display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--muted); }
.trace-line code { color: #cfe2ff; font-size: 11px; }

.tools { padding: 6px 10px 12px; display: flex; flex-direction: column; }
.tool-row {
  display: flex; align-items: center; gap: 12px; padding: 10px 8px; border-radius: 9px; cursor: pointer;
}
.tool-row:hover { background: rgba(79, 140, 255, 0.05); }
.tool-row input { accent-color: var(--accent); flex: none; }
.tool-meta { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px; }
.tool-meta b { color: #dbe7f7; font-size: 13px; font-family: ui-monospace, monospace; }
.tool-desc { color: var(--faint); font-size: 11px; }
.tool-side { display: flex; gap: 6px; flex: none; }

.hint { margin-top: 14px; font-size: 12px; color: var(--faint); line-height: 1.8; }
.hint code { color: #cfe2ff; background: #0f1a2b; padding: 1px 6px; border-radius: 5px; }

.save-bar { display: flex; justify-content: flex-end; }
.save-bar .btn { min-width: 140px; }

@media (max-width: 900px) {
  .grid2 { grid-template-columns: 1fr; }
  .span2 { grid-column: span 1; }
}
</style>
