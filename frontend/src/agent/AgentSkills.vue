<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { api, apiError } from '../api'
import { toast } from '../toast'
import type { AgentSkill } from '../types'
import { fmt } from '../utils'

const emit = defineEmits<{ (e: 'close'): void }>()

const items = ref<AgentSkill[]>([])
const loading = ref(true)
const saving = ref(false)
const importing = ref(false)
const openId = ref<number | null>(null)

const editing = ref(false)
const importOpen = ref(false)

const form = reactive({ id: 0, name: '', title: '', description: '', category: '通用', instructions: '' })
const importText = ref('')

const SOURCE_LABEL: Record<string, string> = { created: '自主新建', imported: '导入' }

const CATEGORIES = ['通用', '排产', '预警', '报工', '数据', '周报']

const total = computed(() => items.value.length)

function sourceLabel(s: AgentSkill) {
  return SOURCE_LABEL[s.source] || s.source
}

function startCreate() {
  form.id = 0
  form.name = ''
  form.title = ''
  form.description = ''
  form.category = '通用'
  form.instructions = ''
  editing.value = true
}

function startEdit(s: AgentSkill) {
  form.id = s.id
  form.name = s.name
  form.title = s.title
  form.description = s.description
  form.category = s.category
  form.instructions = s.instructions
  editing.value = true
}

function replace(item: AgentSkill) {
  const i = items.value.findIndex((x) => x.id === item.id)
  if (i >= 0) items.value[i] = item
  else items.value.unshift(item)
}

async function save() {
  if (saving.value) return
  if (!form.name.trim() || !form.instructions.trim()) {
    toast('技能标识（name）与执行指引都不能为空', 'info')
    return
  }
  saving.value = true
  const payload = {
    name: form.name.trim(),
    title: form.title.trim(),
    description: form.description.trim(),
    category: form.category.trim() || '通用',
    instructions: form.instructions.trim(),
  }
  try {
    if (form.id) {
      const { data } = await api.updateSkill(form.id, payload)
      replace(data.skill)
      toast('已保存', 'success')
    } else {
      const { data } = await api.createSkill(payload)
      replace(data.skill)
      toast('技能已创建，会在匹配任务时被智能体调用', 'success')
    }
    editing.value = false
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    saving.value = false
  }
}

async function doImport() {
  if (importing.value) return
  if (!importText.value.trim()) {
    toast('请先粘贴要导入的技能定义（JSON / Markdown / 纯文本）', 'info')
    return
  }
  importing.value = true
  try {
    const { data } = await api.importSkill({ text: importText.value })
    replace(data.skill)
    importText.value = ''
    importOpen.value = false
    toast('导入成功', 'success')
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    importing.value = false
  }
}

async function toggleEnabled(s: AgentSkill, enabled: boolean) {
  try {
    const { data } = await api.updateSkill(s.id, { enabled })
    replace(data.skill)
    toast(enabled ? '已启用' : '已停用', 'info')
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

async function remove(s: AgentSkill) {
  try {
    await api.deleteSkill(s.id)
    items.value = items.value.filter((x) => x.id !== s.id)
    if (openId.value === s.id) openId.value = null
    if (form.id === s.id) editing.value = false
    toast('已删除', 'success')
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

onMounted(async () => {
  try {
    const { data } = await api.skills()
    items.value = data
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="sk">
    <div class="sk-inner">
      <header class="sk-head">
        <div>
          <h2>技能库</h2>
          <p>把可复用的方法沉淀成技能，智能体在对话里遇到匹配任务时会自动调用；也可以让它用「新建技能」自己沉淀经验。</p>
        </div>
        <div class="sk-head-actions">
          <NButton secondary @click="emit('close')">
            <template #icon><SvgIcon icon="arrowLeft" class="text-13px" /></template>
            回到对话
          </NButton>
          <NButton secondary @click="importOpen = true">
            <template #icon><SvgIcon icon="download" class="text-13px" /></template>
            导入技能
          </NButton>
          <NButton type="primary" @click="startCreate">
            <template #icon><SvgIcon icon="plus" class="text-13px" /></template>
            新建技能
          </NButton>
        </div>
      </header>

      <!-- 新建 / 编辑 -->
      <NCard v-if="editing" :bordered="true" size="small" class="sk-form">
        <template #header>{{ form.id ? '编辑技能' : '新建技能' }}</template>
        <NSpace vertical :size="16">
          <div class="form-row">
            <div class="form-field">
              <div class="f-label">技能标识 name（英文/中文 slug，用于系统提示引用）</div>
              <NInput v-model:value="form.name" maxlength="64" placeholder="例如 weekly-warning-digest" />
            </div>
            <div class="form-field">
              <div class="f-label">标题 title（给人看的名称）</div>
              <NInput v-model:value="form.title" maxlength="120" placeholder="例如 每周交期预警周报" />
            </div>
          </div>

          <div class="form-row">
            <div class="form-field">
              <div class="f-label">分类</div>
              <div class="cats">
                <NButton
                  v-for="c in CATEGORIES"
                  :key="c"
                  size="small"
                  :type="form.category === c ? 'primary' : 'default'"
                  :secondary="form.category !== c"
                  @click="form.category = c"
                >
                  {{ c }}
                </NButton>
              </div>
            </div>
          </div>

          <div>
            <div class="f-label">用途说明 description（一句话说清何时用）</div>
            <NInput v-model:value="form.description" maxlength="4000" placeholder="例如 汇总未来 7 天三级交期预警并给出应对建议" />
          </div>

          <div>
            <div class="f-label">执行指引 instructions（智能体按这段步骤执行）</div>
            <NInput
              v-model:value="form.instructions"
              type="textarea"
              :autosize="{ minRows: 6, maxRows: 16 }"
              placeholder="写清步骤，例如：&#10;1. 用 get_warnings 扫描三级预警；&#10;2. 对每张超期订单用 get_risk_radar 查风险；&#10;3. 汇总成周报表格。"
            />
          </div>

          <div class="form-actions">
            <NButton secondary @click="editing = false">取消</NButton>
            <NButton type="primary" :loading="saving" @click="save">保存</NButton>
          </div>
        </NSpace>
      </NCard>

      <!-- 导入 -->
      <NCard v-if="importOpen" :bordered="true" size="small" class="sk-form">
        <template #header>导入技能</template>
        <NSpace vertical :size="14">
          <p class="sk-hint">粘贴一段技能定义，自动识别三种格式：JSON、Markdown（frontmatter + 正文）、纯文本（首行作标题、全文作执行指引）。</p>
          <NInput
            v-model:value="importText"
            type="textarea"
            :autosize="{ minRows: 8, maxRows: 18 }"
            placeholder='例如 JSON：{"name":"weekly-report","title":"每周周报","instructions":"1. 读 KPI；2. 汇总。"}'
          />
          <div class="form-actions">
            <NButton secondary @click="importOpen = false">取消</NButton>
            <NButton type="primary" :loading="importing" @click="doImport">导入</NButton>
          </div>
        </NSpace>
      </NCard>

      <!-- 列表 -->
      <NSpin v-if="loading" class="sk-none" />

      <NEmpty v-else-if="!items.length && !editing && !importOpen" description="技能库还是空的" class="sk-none">
        <template #extra>
          <NSpace justify="center">
            <NButton secondary @click="importOpen = true">导入第一个</NButton>
            <NButton type="primary" @click="startCreate">
              <template #icon><SvgIcon icon="plus" class="text-13px" /></template>
              新建第一个
            </NButton>
          </NSpace>
        </template>
      </NEmpty>

      <div v-else class="sk-list">
        <div class="sk-count">共 {{ total }} 个技能</div>
        <article v-for="s in items" :key="s.id" class="skill" :class="{ off: !s.enabled }">
          <div class="skill-main">
            <span class="skill-ico"><SvgIcon icon="bolt" class="text-15px" /></span>
            <div class="skill-text">
              <div class="skill-title">
                <strong>{{ s.title || s.name }}</strong>
                <NTag size="tiny" :bordered="false">{{ s.category }}</NTag>
                <NTag size="tiny" :bordered="false" :type="s.source === 'imported' ? 'info' : 'default'">{{ sourceLabel(s) }}</NTag>
                <code class="skill-name">{{ s.name }}</code>
              </div>
              <div v-if="s.description" class="skill-desc">{{ s.description }}</div>
              <div class="skill-sub">
                <span>{{ s.created_by ? `${s.created_by} · ` : '' }}{{ fmt(s.updated_at || s.created_at) }}</span>
                <span v-if="!s.enabled">· 已停用</span>
              </div>

              <div v-if="openId === s.id" class="skill-instr">
                <div class="skill-instr-label">执行指引</div>
                <pre>{{ s.instructions }}</pre>
              </div>
            </div>
          </div>

          <div class="skill-actions">
            <NSwitch :value="s.enabled" size="small" :title="s.enabled ? '停用技能' : '启用技能'" @update:value="(v: boolean) => toggleEnabled(s, v)" />

            <NTooltip placement="bottom">
              <template #trigger>
                <NButton
                  quaternary
                  circle
                  size="small"
                  :type="openId === s.id ? 'primary' : 'default'"
                  @click="openId = openId === s.id ? null : s.id"
                >
                  <template #icon><SvgIcon :icon="openId === s.id ? 'chevronUp' : 'chevronDown'" class="text-13px" /></template>
                </NButton>
              </template>
              查看执行指引
            </NTooltip>

            <NTooltip placement="bottom">
              <template #trigger>
                <NButton quaternary circle size="small" @click="startEdit(s)">
                  <template #icon><SvgIcon icon="pen" class="text-13px" /></template>
                </NButton>
              </template>
              编辑
            </NTooltip>

            <NPopconfirm @positive-click="remove(s)">
              <template #trigger>
                <NButton quaternary circle size="small" type="error">
                  <template #icon><SvgIcon icon="trash" class="text-13px" /></template>
                </NButton>
              </template>
              删除该技能？
            </NPopconfirm>
          </div>
        </article>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sk { flex: 1; min-height: 0; overflow-y: auto; }
.sk-inner { width: 100%; max-width: var(--thread-w); margin: 0 auto; padding: 26px 28px 40px; display: flex; flex-direction: column; gap: 16px; }

.sk-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.sk-head h2 { margin: 0; font-size: 20px; font-weight: 700; color: var(--text-bright); }
.sk-head p { margin: 5px 0 0; font-size: 12.5px; color: var(--text-3); line-height: 1.6; max-width: 640px; }
.sk-head-actions { display: flex; align-items: center; gap: 8px; flex: none; flex-wrap: wrap; }

.sk-none { display: flex; flex-direction: column; align-items: center; padding: 46px 20px; text-align: center; }

.sk-form { border-radius: 14px; }
.sk-hint { margin: 0; font-size: 12px; color: var(--text-3); line-height: 1.6; }

.f-label { font-size: 11px; font-weight: 600; color: var(--text-4); margin-bottom: 6px; }
.form-row { display: flex; gap: 12px; flex-wrap: wrap; }
.form-field { flex: 1; min-width: 220px; display: flex; flex-direction: column; }
.cats { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.form-actions { display: flex; justify-content: flex-end; gap: 8px; }

/* 列表 */
.sk-count { font-size: 11px; color: var(--text-4); padding: 0 2px; }
.sk-list { display: flex; flex-direction: column; gap: 10px; }
.skill {
  display: flex; flex-wrap: wrap; align-items: flex-start; gap: 10px 12px; padding: 13px 14px;
  border-radius: 14px; background: var(--panel); border: 1px solid var(--line); box-shadow: var(--shadow-xs);
  transition: border-color 0.16s ease;
}
.skill:hover { border-color: var(--line-strong); }
.skill.off { opacity: 0.66; }
.skill-main { flex: 1 1 300px; min-width: 0; display: flex; align-items: flex-start; gap: 11px; }
.skill-ico {
  width: 30px; height: 30px; flex: none; border-radius: 9px; display: grid; place-items: center;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.skill-text { min-width: 0; display: flex; flex-direction: column; gap: 3px; }
.skill-title { display: flex; align-items: center; gap: 8px; min-width: 0; flex-wrap: wrap; }
.skill-title strong { font-size: 13.5px; font-weight: 650; color: var(--text-bright); }
.skill-name {
  font-family: var(--mono); font-size: 10.5px; color: var(--text-4); padding: 1px 6px; border-radius: 5px;
  background: var(--bg-soft); border: 1px solid var(--line-soft);
}
.skill-desc { font-size: 12px; color: var(--text-2); line-height: 1.55; }
.skill-sub { display: flex; flex-wrap: wrap; gap: 6px; font-size: 11px; color: var(--text-4); }

.skill-instr { margin-top: 8px; padding: 10px 12px; border-radius: 10px; background: var(--bg-soft); border: 1px solid var(--line-soft); }
.skill-instr-label { font-size: 10.5px; font-weight: 600; color: var(--text-4); margin-bottom: 6px; }
.skill-instr pre { margin: 0; font-family: var(--mono); font-size: 11.5px; line-height: 1.6; color: var(--text-2); white-space: pre-wrap; word-break: break-word; }

.skill-actions { flex: none; display: flex; align-items: center; gap: 2px; margin-left: auto; }

@media (max-width: 760px) {
  .sk-inner { padding: 18px 14px 28px; }
  .sk-head h2 { font-size: 18px; }
  .skill-actions { width: 100%; justify-content: flex-end; }
}
</style>
