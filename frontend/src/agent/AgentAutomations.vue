<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { api, apiError } from '../api'
import { toast } from '../toast'
import { markDone } from './onboarding'
import type { AutomationItem, AutomationKind, AutomationRun } from '../types'
import { fmt } from '../utils'
import DigestCard from './cards/DigestCard.vue'

const emit = defineEmits<{ (e: 'followup', text: string): void; (e: 'close'): void }>()

const WEEKDAYS = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

const items = ref<AutomationItem[]>([])
const kinds = ref<AutomationKind[]>([])
const loading = ref(true)
const saving = ref(false)
const runningId = ref<number | null>(null)
const openId = ref<number | null>(null)
const runs = reactive<Record<number, AutomationRun[]>>({})
const runsLoading = ref<number | null>(null)

const form = reactive({ id: 0, name: '', kind: '', time_of_day: '08:00', weekdays: [] as number[] })
const editing = ref(false)

const kindByKey = computed(() => Object.fromEntries(kinds.value.map((k) => [k.key, k])))
const iconOf = (kind: string) => kindByKey.value[kind]?.icon || 'repeat'

function scheduleText(a: AutomationItem): string {
  const days = (a.weekdays || []).slice().sort((x, y) => x - y)
  const every = !days.length || days.length === 7
  return `${every ? '每天' : days.map((d) => WEEKDAYS[d]).join('、')} ${a.time_of_day}`
}

function startCreate() {
  if (!kinds.value.length) return
  form.id = 0
  form.name = ''
  form.kind = kinds.value[0]?.key || 'warnings'
  form.time_of_day = '08:00'
  form.weekdays = []
  editing.value = true
}

function startEdit(a: AutomationItem) {
  form.id = a.id
  form.name = a.name
  form.kind = a.kind
  form.time_of_day = a.time_of_day
  form.weekdays = (a.weekdays || []).slice()
  editing.value = true
}

function toggleDay(d: number) {
  const i = form.weekdays.indexOf(d)
  if (i >= 0) form.weekdays.splice(i, 1)
  else form.weekdays.push(d)
}

function replace(item: AutomationItem) {
  const i = items.value.findIndex((x) => x.id === item.id)
  if (i >= 0) items.value[i] = item
  else items.value.unshift(item)
}

async function save() {
  if (saving.value) return
  if (!form.kind) return
  saving.value = true
  const payload = {
    name: form.name.trim() || kindByKey.value[form.kind]?.label || '自动巡检',
    kind: form.kind,
    time_of_day: form.time_of_day || '08:00',
    weekdays: form.weekdays.slice(),
  }
  try {
    if (form.id) {
      const { data } = await api.updateAutomation(form.id, payload)
      replace(data)
      toast('已保存', 'success')
    } else {
      const { data } = await api.createAutomation(payload)
      replace(data)
      markDone('auto')
      toast('巡检已创建，到点会自动运行', 'success')
    }
    editing.value = false
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    saving.value = false
  }
}

async function toggleEnabled(a: AutomationItem, enabled: boolean) {
  try {
    const { data } = await api.updateAutomation(a.id, { enabled })
    replace(data)
    toast(enabled ? '已启用' : '已暂停', 'info')
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

async function runNow(a: AutomationItem) {
  if (runningId.value) return
  runningId.value = a.id
  try {
    const { data } = await api.runAutomation(a.id)
    replace(data.automation)
    runs[a.id] = [data.run, ...(runs[a.id] || [])].slice(0, 20)
    openId.value = a.id
    toast(data.run.status === 'ok' ? '巡检完成' : '巡检失败，见结果', data.run.status === 'ok' ? 'success' : 'error')
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    runningId.value = null
  }
}

async function toggleRuns(a: AutomationItem) {
  if (openId.value === a.id) {
    openId.value = null
    return
  }
  openId.value = a.id
  if (runs[a.id]) return
  runsLoading.value = a.id
  try {
    const { data } = await api.automationRuns(a.id)
    runs[a.id] = data
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    runsLoading.value = null
  }
}

async function remove(a: AutomationItem) {
  try {
    await api.deleteAutomation(a.id)
    items.value = items.value.filter((x) => x.id !== a.id)
    delete runs[a.id]
    if (openId.value === a.id) openId.value = null
    if (form.id === a.id) editing.value = false
    toast('已删除', 'success')
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

onMounted(async () => {
  try {
    const [k, list] = await Promise.all([api.automationKinds(), api.automations()])
    kinds.value = k.data
    items.value = list.data
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="auto">
    <div class="auto-inner">
      <header class="auto-head">
        <div>
          <h2>自动巡检</h2>
          <p>到点自动跑一次只读检查，结果留在这里；不调用大模型，不改动任何数据。</p>
        </div>
        <div class="auto-head-actions">
          <NButton secondary @click="emit('close')">
            <template #icon><SvgIcon icon="arrowLeft" class="text-13px" /></template>
            回到对话
          </NButton>
          <NButton type="primary" :disabled="loading || !kinds.length" @click="startCreate">
            <template #icon><SvgIcon icon="plus" class="text-13px" /></template>
            新建巡检
          </NButton>
        </div>
      </header>

      <!-- 新建 / 编辑 -->
      <NCard v-if="editing" :bordered="true" size="small" class="auto-form">
        <template #header>新建巡检</template>
        <NSpace vertical :size="16">
          <div>
            <div class="f-label">检查什么</div>
            <div class="kinds">
              <NTooltip v-for="k in kinds" :key="k.key" placement="bottom">
                <template #trigger>
                  <NButton
                    size="small"
                    :type="form.kind === k.key ? 'primary' : 'default'"
                    :secondary="form.kind !== k.key"
                    @click="form.kind = k.key"
                  >
                    <template #icon><SvgIcon :icon="k.icon" class="text-14px" /></template>
                    {{ k.label }}
                  </NButton>
                </template>
                {{ k.description }}
              </NTooltip>
            </div>
          </div>

          <div class="form-row">
            <div class="form-field">
              <div class="f-label">名称</div>
              <NInput v-model:value="form.name" maxlength="80" :placeholder="kindByKey[form.kind]?.label || '自动巡检'" />
            </div>
            <div class="form-field narrow">
              <div class="f-label">每天几点</div>
              <NTimePicker
                :formatted-value="form.time_of_day"
                format="HH:mm"
                class="w-full"
                @update:formatted-value="(v: string) => (form.time_of_day = v)"
              />
            </div>
          </div>

          <div>
            <div class="f-label">星期（都不选 = 每天）</div>
            <div class="days">
              <NButton
                v-for="(d, i) in WEEKDAYS"
                :key="d"
                size="small"
                :type="form.weekdays.includes(i) ? 'primary' : 'default'"
                :secondary="!form.weekdays.includes(i)"
                @click="toggleDay(i)"
              >
                {{ d }}
              </NButton>
            </div>
          </div>

          <div class="form-actions">
            <NButton secondary @click="editing = false">取消</NButton>
            <NButton type="primary" :loading="saving" @click="save">保存</NButton>
          </div>
        </NSpace>
      </NCard>

      <!-- 列表 -->
      <NSpin v-if="loading" class="auto-none" />

      <NEmpty v-else-if="!items.length && !editing" description="还没有巡检任务" class="auto-none">
        <template #extra>
          <NButton type="primary" :disabled="!kinds.length" @click="startCreate">
            <template #icon><SvgIcon icon="plus" class="text-13px" /></template>
            新建第一个
          </NButton>
        </template>
      </NEmpty>

      <div v-else class="auto-list">
        <article v-for="a in items" :key="a.id" class="task" :class="{ off: !a.enabled }">
          <div class="task-main">
            <span class="task-ico"><SvgIcon :icon="iconOf(a.kind)" class="text-15px" /></span>
            <div class="task-text">
              <div class="task-title">
                <strong>{{ a.name }}</strong>
                <NTag size="tiny" :bordered="false">{{ a.label }}</NTag>
              </div>
              <div class="task-sub">
                <span><SvgIcon icon="clock2" class="text-11px" />{{ scheduleText(a) }}</span>
                <span v-if="a.enabled && a.next_run_at">· 下次 {{ fmt(a.next_run_at) }}</span>
                <span v-else-if="!a.enabled">· 已暂停</span>
              </div>
              <div v-if="a.last_summary" class="task-last" :class="a.last_status === 'ok' ? 'ok' : 'bad'">
                <i></i>{{ a.last_summary }}
                <span class="wb-num">{{ fmt(a.last_run_at) }}</span>
              </div>
            </div>
          </div>

          <div class="task-actions">
            <NSwitch :value="a.enabled" size="small" :title="a.enabled ? '暂停巡检' : '启用巡检'" @update:value="(v: boolean) => toggleEnabled(a, v)" />

            <NTooltip placement="bottom">
              <template #trigger>
                <NButton quaternary circle size="small" :loading="runningId === a.id" title="立即运行" @click="runNow(a)">
                  <template #icon><SvgIcon v-if="runningId !== a.id" icon="play2" class="text-13px" /></template>
                </NButton>
              </template>
              立即运行
            </NTooltip>

            <NTooltip placement="bottom">
              <template #trigger>
                <NButton quaternary circle size="small" :type="openId === a.id ? 'primary' : 'default'" @click="toggleRuns(a)">
                  <template #icon><SvgIcon :icon="openId === a.id ? 'chevronUp' : 'chevronDown'" class="text-13px" /></template>
                </NButton>
              </template>
              运行记录
            </NTooltip>

            <NTooltip placement="bottom">
              <template #trigger>
                <NButton quaternary circle size="small" @click="startEdit(a)">
                  <template #icon><SvgIcon icon="pen" class="text-13px" /></template>
                </NButton>
              </template>
              编辑
            </NTooltip>

            <NPopconfirm @positive-click="remove(a)">
              <template #trigger>
                <NButton quaternary circle size="small" type="error">
                  <template #icon><SvgIcon icon="trash" class="text-13px" /></template>
                </NButton>
              </template>
              删除该巡检任务？
            </NPopconfirm>
          </div>

          <div v-if="openId === a.id" class="task-runs">
            <div v-if="runsLoading === a.id" class="runs-none">加载中…</div>
            <div v-else-if="!runs[a.id]?.length" class="runs-none">还没有运行过，点「立即运行」试一次。</div>
            <template v-else>
              <div v-for="r in runs[a.id]" :key="r.id" class="run">
                <div class="run-head">
                  <NTag size="tiny" :bordered="false">{{ r.trigger === 'manual' ? '手动' : '定时' }}</NTag>
                  <NTag size="tiny" :bordered="false" :type="r.status === 'ok' ? 'success' : 'error'">
                    {{ r.status === 'ok' ? '正常' : '失败' }}
                  </NTag>
                </div>
                <DigestCard :digest="r.digest" @followup="(t) => emit('followup', t)" />
              </div>
            </template>
          </div>
        </article>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auto { flex: 1; min-height: 0; overflow-y: auto; }
.auto-inner { width: 100%; max-width: var(--thread-w); margin: 0 auto; padding: 26px 28px 40px; display: flex; flex-direction: column; gap: 16px; }

.auto-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.auto-head h2 { margin: 0; font-size: 20px; font-weight: 700; color: var(--text-bright); }
.auto-head p { margin: 5px 0 0; font-size: 12.5px; color: var(--text-3); line-height: 1.6; }
.auto-head-actions { display: flex; align-items: center; gap: 8px; flex: none; }

.auto-none { display: flex; flex-direction: column; align-items: center; padding: 46px 20px; text-align: center; }

.auto-form { border-radius: 14px; }

.f-label { font-size: 11px; font-weight: 600; color: var(--text-4); margin-bottom: 6px; }
.w-full { width: 100%; }

.form-row { display: flex; gap: 12px; flex-wrap: wrap; }
.form-field { flex: 1; min-width: 200px; display: flex; flex-direction: column; }
.form-field.narrow { flex: none; width: 150px; }

.kinds { display: flex; flex-wrap: wrap; gap: 6px; }
.days { display: flex; flex-wrap: wrap; gap: 5px; }
.form-actions { display: flex; justify-content: flex-end; gap: 8px; }

/* 列表 */
.auto-list { display: flex; flex-direction: column; gap: 10px; }
.task {
  display: flex; flex-wrap: wrap; align-items: flex-start; gap: 10px 12px; padding: 13px 14px;
  border-radius: 14px; background: var(--panel); border: 1px solid var(--line); box-shadow: var(--shadow-xs);
  transition: border-color 0.16s ease;
}
.task:hover { border-color: var(--line-strong); }
.task.off { opacity: 0.66; }
.task-main { flex: 1 1 300px; min-width: 0; display: flex; align-items: flex-start; gap: 11px; }
.task-ico {
  width: 30px; height: 30px; flex: none; border-radius: 9px; display: grid; place-items: center;
  color: var(--accent); background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.task-text { min-width: 0; display: flex; flex-direction: column; gap: 3px; }
.task-title { display: flex; align-items: center; gap: 8px; min-width: 0; flex-wrap: wrap; }
.task-title strong { font-size: 13.5px; font-weight: 650; color: var(--text-bright); }
.task-sub { display: flex; flex-wrap: wrap; gap: 6px; font-size: 11.5px; color: var(--text-3); }
.task-sub span { display: inline-flex; align-items: center; gap: 4px; }
.task-sub :deep(svg) { color: var(--text-4); }
.task-last { display: flex; align-items: baseline; gap: 6px; font-size: 11.5px; line-height: 1.55; color: var(--text-2); }
.task-last i { flex: none; width: 5px; height: 5px; border-radius: 50%; background: var(--ok); transform: translateY(-1px); }
.task-last.bad i { background: var(--bad); }
.task-last .wb-num { flex: none; margin-left: auto; font-size: 10.5px; color: var(--text-4); }

.task-actions { flex: none; display: flex; align-items: center; gap: 2px; margin-left: auto; }

.task-runs { flex: 1 1 100%; display: flex; flex-direction: column; gap: 10px; padding-top: 10px; border-top: 1px dashed var(--line); }
.runs-none { font-size: 11.5px; color: var(--text-4); padding: 6px 0; }
.run { display: flex; flex-direction: column; gap: 8px; padding: 10px 12px; border-radius: 11px; background: var(--bg-soft); border: 1px solid var(--line-soft); }
.run-head { display: flex; align-items: center; gap: 7px; font-size: 10.5px; color: var(--text-4); }

@media (max-width: 760px) {
  .auto-inner { padding: 18px 14px 28px; }
  .auto-head h2 { font-size: 18px; }
  .task-actions { width: 100%; justify-content: flex-end; }
}
</style>
