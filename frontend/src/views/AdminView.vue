<script setup lang="ts">
import { computed, h, onMounted, ref } from 'vue'
import { api, apiError } from '../api'
import { useAuthStore } from '@/store/modules/auth'
import { useDataStore } from '@/store/modules/data'
import { toast } from '../toast'
import { fmt, pct, num } from '../utils'
import { NTag } from 'naive-ui'
import { toneType } from '@/utils/tone'

const auth = useAuthStore()
const data = useDataStore()

const plan = ref<any>(null)
const versions = ref<any[]>([])
const users = ref<any[]>([])
const audits = ref<any[]>([])
const rollbackId = ref<number | null>(null)
const acting = ref('')
const rolling = ref(false)

const newUser = ref({ username: '', password: '', full_name: '', role: 'planner' })

const currentVersion = computed(() => plan.value?.version || {})
const history = computed(() => plan.value?.history || [])
const rollbackTargets = computed(() => versions.value.filter((v) => v.id !== currentVersion.value.id))

const statusLabel: Record<string, string> = {
  ok: '草稿', submitted: '待审批', approved: '已审批', rejected: '已驳回', published: '已发布', archived: '已归档',
}

/** 审批流程步骤（用于顶部步骤条） */
const FLOW = [
  { key: 'ok', label: '草稿', icon: 'clipboard' },
  { key: 'submitted', label: '待审批', icon: 'send' },
  { key: 'approved', label: '已审批', icon: 'checkCircle' },
  { key: 'published', label: '已发布', icon: 'shield' },
]
const flowIndex = computed(() => {
  const s = currentVersion.value.status
  const i = FLOW.findIndex((f) => f.key === s)
  return i < 0 ? (s === 'archived' ? 3 : 0) : i
})

const allowedActions = computed(() => {
  const s = currentVersion.value.status || 'ok'
  const isAdmin = auth.isAdmin
  const actions: { key: string; label: string; icon: string; danger?: boolean }[] = []
  if (s === 'ok' || s === 'rejected') actions.push({ key: 'submit', label: '提交审批', icon: 'send' })
  if (s === 'submitted') {
    actions.push({ key: 'approve', label: '审批通过', icon: 'check' }, { key: 'reject', label: '驳回', icon: 'close', danger: true })
    if (isAdmin) actions.push({ key: 'publish', label: '直接发布', icon: 'shield' })
  }
  if (s === 'approved') actions.push({ key: 'publish', label: '发布计划', icon: 'shield' })
  return actions
})

async function load() {
  const [p, v, u, a] = await Promise.all([api.planState(), api.versions(), api.users(), api.audits(50)])
  plan.value = p.data
  versions.value = v.data
  users.value = u.data
  audits.value = a.data
  await data.refreshPlanStatus()
}

async function act(key: string) {
  const id = currentVersion.value.id
  if (!id) return toast('当前没有排产版本', 'error')
  if (acting.value) return
  acting.value = key
  try {
    await data.planTransition(id, key, `${statusLabel[key] || key}（${auth.role}）`)
    toast(`版本 #${id} ${statusLabel[key] || key}成功`, 'success')
    await load()
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    acting.value = ''
  }
}

async function rollback() {
  if (!rollbackId.value) return toast('请选择要回滚到的版本', 'error')
  if (rolling.value) return
  rolling.value = true
  try {
    await data.planTransition(rollbackId.value, 'rollback', `回滚至版本 #${rollbackId.value}`)
    toast('回滚成功（已克隆为新版本）', 'success')
    rollbackId.value = null
    await load()
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    rolling.value = false
  }
}

async function createUser() {
  const u = newUser.value
  if (!u.username || !u.password) return toast('账号与口令必填', 'error')
  try {
    await api.createUser(u.username, u.password, u.full_name, u.role)
    toast(`账号 ${u.username} 已创建`, 'success')
    newUser.value = { username: '', password: '', full_name: '', role: 'planner' }
    users.value = (await api.users()).data
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

const ROLE_LABEL: Record<string, string> = { admin: '管理员', planner: '计划员', operator: '操作工', viewer: '访客' }

/* =====================================================================
   以下为 Naive UI 表格列与渲染辅助（仅样式层，不改变任何数据流/逻辑）
   ===================================================================== */

/** 状态 -> Naive UI 语义色（NTag / NTimeline 共用） */
const statusType = (s?: string): 'default' | 'success' | 'warning' | 'info' | 'error' =>
  s === 'published' ? 'success' : s === 'submitted' ? 'warning' : s === 'approved' ? 'info' : s === 'rejected' ? 'error' : 'default'

const roleTone = (role: string): 'bad' | 'info' | 'mute' =>
  role === 'admin' ? 'bad' : role === 'planner' ? 'info' : 'mute'

const roleOptions = [
  { label: '管理员', value: 'admin' },
  { label: '计划员', value: 'planner' },
  { label: '操作工', value: 'operator' },
  { label: '访客', value: 'viewer' },
]

const monoCell = (text: any) => h('span', { style: { color: 'var(--code)', fontWeight: '600' } }, text)

const userColumns: any[] = [
  { title: '账号', key: 'username', width: 130, render: (row: any) => monoCell(row.username) },
  { title: '姓名', key: 'full_name', render: (row: any) => row.full_name || '—' },
  { title: '角色', key: 'role', width: 90, render: (row: any) => h(NTag, { type: toneType(roleTone(row.role)), size: 'small', round: true, bordered: false }, { default: () => ROLE_LABEL[row.role] || row.role }) },
  { title: '状态', key: 'active', width: 80, render: (row: any) => h(NTag, { type: toneType(row.active ? 'ok' : 'mute'), size: 'small', round: true, bordered: false }, { default: () => (row.active ? '启用' : '停用') }) },
  { title: '最近登录', key: 'last_login', render: (row: any) => fmt(row.last_login) },
]

const auditColumns: any[] = [
  { title: '时间', key: 'created_at', width: 150, render: (row: any) => fmt(row.created_at) },
  { title: '操作人', key: 'actor', width: 120, render: (row: any) => row.actor || '—' },
  { title: '角色', key: 'role', width: 90, render: (row: any) => h(NTag, { type: toneType('mute'), size: 'small', round: true, bordered: false }, { default: () => ROLE_LABEL[row.role] || row.role }) },
  { title: '动作', key: 'action', width: 140, render: (row: any) => monoCell(row.action) },
  { title: '对象', key: 'target', render: (row: any) => row.target || '—' },
]

onMounted(load)
</script>

<template>
  <NSpace vertical :size="16" class="admin">
    <!-- 计划审批与发布 -->
    <NCard :bordered="false" class="card-wrapper">
      <template #header>
        <div class="pane-head">
          <h2>计划审批与发布</h2>
          <NTag size="small" :bordered="false" :type="statusType(currentVersion.status)">
            {{ statusLabel[currentVersion.status] || currentVersion.status || '未排产' }}
          </NTag>
        </div>
      </template>

      <div class="plan-body">
        <!-- 审批流程步骤条 -->
        <div class="flow-band">
          <NSteps :current="flowIndex" size="small">
            <NStep v-for="f in FLOW" :key="f.key" :title="f.label" />
          </NSteps>
        </div>

        <div class="plan-meta">
          <div class="meta-item"><span>当前版本</span><b>#{{ currentVersion.id || '-' }}</b></div>
          <div class="meta-item"><span>策略 / 求解器</span><b>{{ currentVersion.strategy || '-' }} · {{ currentVersion.solver || '-' }}</b></div>
          <div class="meta-item"><span>按期率</span><b>{{ pct(currentVersion.metrics?.kpis?.on_time_rate) }}</b></div>
          <div class="meta-item"><span>拖期</span><b>{{ currentVersion.metrics?.kpis?.orders_late ?? '-' }} 单</b></div>
          <div class="meta-item"><span>耗时</span><b>{{ num(currentVersion.solve_seconds, 1) }}s</b></div>
        </div>

        <div class="actions">
          <NButton
            v-for="a in allowedActions"
            :key="a.key"
            :type="a.danger ? 'error' : 'primary'"
            :loading="acting === a.key"
            :disabled="!!acting"
            @click="act(a.key)"
          >
            <template #icon><SvgIcon v-if="acting !== a.key" :icon="a.icon" class="text-14px" /></template>
            {{ a.label }}
          </NButton>
          <span v-if="!allowedActions.length" class="no-action"><SvgIcon icon="info" class="text-14px" />当前状态无可执行操作</span>
        </div>

        <div class="rollback">
          <NSelect
            v-model:value="rollbackId"
            class="rollback-select"
            clearable
            placeholder="选择要回滚到的历史版本…"
            :options="rollbackTargets.map((v) => ({ label: `#${v.id} · ${fmt(v.created_at)} · ${v.strategy} · 按期率 ${pct(v.metrics?.kpis?.on_time_rate)}`, value: v.id }))"
          />
          <NButton type="error" :loading="rolling" :disabled="!rollbackId" @click="rollback">
            <template #icon><SvgIcon v-if="!rolling" icon="history" class="text-14px" /></template>
            回滚（克隆为新版本）
          </NButton>
        </div>

        <div v-if="history.length" class="history">
          <div class="block-title"><SvgIcon icon="route" class="text-13px" />审批轨迹</div>
          <NTimeline class="tl">
            <NTimelineItem v-for="(h, i) in history" :key="i" :type="statusType(h.status)">
              <template #header>
                <div class="tl-head">
                  <span class="tl-status">{{ statusLabel[h.status] || h.status }}</span>
                  <span class="tl-actor"><SvgIcon icon="user" class="text-12px" />{{ h.actor }}</span>
                  <span class="tl-time">{{ fmt(h.created_at) }}</span>
                </div>
              </template>
              <span v-if="h.note" class="tl-note">{{ h.note }}</span>
            </NTimelineItem>
          </NTimeline>
        </div>
      </div>
    </NCard>

    <div class="two-col">
      <!-- 账号管理 -->
      <NCard v-if="auth.isAdmin" :bordered="false" class="card-wrapper">
        <template #header>
          <div class="pane-head">
            <h2>账号管理</h2>
            <span class="pane-sub">仅管理员可见</span>
          </div>
        </template>

        <NDataTable
          :columns="userColumns"
          :data="users"
          :row-key="(row: any) => row.username"
          size="small"
          :bordered="false"
        >
          <template #empty><NEmpty description="暂无账号" /></template>
        </NDataTable>

        <div class="create-form">
          <div class="block-title"><SvgIcon icon="plus" class="text-13px" />新建账号</div>
          <div class="grid4">
            <div class="field"><label>账号</label><NInput v-model:value="newUser.username" size="small" placeholder="如 zhangsan" /></div>
            <div class="field"><label>口令</label><NInput v-model:value="newUser.password" type="password" size="small" show-password-on="click" placeholder="至少 8 位" /></div>
            <div class="field"><label>姓名</label><NInput v-model:value="newUser.full_name" size="small" placeholder="张三" /></div>
            <div class="field"><label>角色</label><NSelect v-model:value="newUser.role" size="small" :options="roleOptions" /></div>
          </div>
          <NButton type="primary" class="create-btn" @click="createUser">
            <template #icon><SvgIcon icon="plus" class="text-14px" /></template>
            新建账号
          </NButton>
        </div>
      </NCard>

      <!-- 审计流水 -->
      <NCard v-if="auth.isAdmin" :bordered="false" class="card-wrapper">
        <template #header>
          <div class="pane-head">
            <h2>审计流水</h2>
            <span class="pane-sub">最近 50 条</span>
          </div>
        </template>

        <NDataTable
          :columns="auditColumns"
          :data="audits"
          :row-key="(row: any) => row.id"
          size="small"
          :bordered="false"
          :max-height="420"
        >
          <template #empty><NEmpty description="暂无审计记录" /></template>
        </NDataTable>
      </NCard>
    </div>
  </NSpace>
</template>

<style scoped>
.admin { width: 100%; }

.pane-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.pane-head h2 {
  margin: 0; font-size: 15px; font-weight: 650; letter-spacing: 0.2px; color: var(--text-bright);
  display: inline-flex; align-items: center; gap: 9px;
}
.pane-head h2::before {
  content: ""; width: 3px; height: 14px; border-radius: 2px; flex: none;
  background: linear-gradient(180deg, var(--accent), var(--accent-soft));
  box-shadow: 0 0 10px var(--accent-ring);
}
.pane-sub { color: var(--text-4); font-size: 11px; }

.plan-body { padding: 4px 2px 2px; }

.flow-band {
  padding: 14px 16px; margin-bottom: 16px;
  background: var(--deep); border: 1px solid var(--line-soft); border-radius: var(--radius);
}

.plan-meta { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin-bottom: 16px; }
.meta-item {
  background: var(--deep); border: 1px solid var(--line-soft); border-radius: 10px; padding: 11px 13px;
  display: flex; flex-direction: column; gap: 4px;
  transition: border-color 0.16s ease, transform 0.22s var(--ease-out);
}
.meta-item:hover { border-color: var(--line-strong); transform: translateY(-2px); }
.meta-item span { color: var(--text-3); font-size: 11px; }
.meta-item b { color: var(--text-bright); font-size: 14px; font-variant-numeric: tabular-nums; }

.actions { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
.no-action { display: inline-flex; align-items: center; gap: 6px; color: var(--text-4); font-size: 12px; }

.rollback { display: flex; gap: 10px; margin-top: 14px; }
.rollback-select { flex: 1; }

.history { margin-top: 18px; }
.block-title { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--text-4); margin-bottom: 12px; letter-spacing: 0.3px; }

.tl { margin-top: 2px; }
.tl-head { display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; }
.tl-status { color: var(--text-bright); font-weight: 600; }
.tl-actor { color: var(--text-3); display: inline-flex; align-items: center; gap: 4px; }
.tl-time { color: var(--text-4); font-variant-numeric: tabular-nums; font-size: 12px; }
.tl-note { color: var(--text-4); font-style: italic; }

.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; }

.create-form { padding-top: 16px; margin-top: 16px; border-top: 1px solid var(--line-soft); }
.grid4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
.field label { display: block; margin: 0 0 5px; color: var(--text-3); font-size: 11px; }
.create-btn { margin-top: 14px; }

@media (max-width: 1100px) {
  .plan-meta { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .two-col { grid-template-columns: 1fr; }
  .grid4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
