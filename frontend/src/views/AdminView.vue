<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api, apiError } from '../api'
import { useAuthStore } from '../stores/auth'
import { useDataStore } from '../stores/data'
import { toast } from '../toast'
import { fmt, pct, num } from '../utils'
import Pill from '../components/Pill.vue'
import AppIcon from '../components/common/AppIcon.vue'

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

onMounted(load)
</script>

<template>
  <div class="admin">
    <!-- 计划审批 -->
    <section class="card reveal" style="--i: 0">
      <div class="card-head">
        <h2>计划审批与发布</h2>
        <Pill :tone="currentVersion.status === 'published' ? 'ok' : currentVersion.status === 'submitted' ? 'warn' : currentVersion.status === 'approved' ? 'info' : currentVersion.status === 'rejected' ? 'bad' : 'mute'">
          {{ statusLabel[currentVersion.status] || currentVersion.status || '未排产' }}
        </Pill>
      </div>
      <div class="plan-body">
        <!-- 流程步骤条 -->
        <ol class="flow">
          <li
            v-for="(f, i) in FLOW"
            :key="f.key"
            class="flow-step"
            :class="{ done: i < flowIndex, current: i === flowIndex }"
          >
            <span class="flow-dot"><AppIcon :name="i < flowIndex ? 'check' : f.icon" :size="14" /></span>
            <span class="flow-label">{{ f.label }}</span>
            <span v-if="i < FLOW.length - 1" class="flow-line"><i :style="{ width: i < flowIndex ? '100%' : '0%' }"></i></span>
          </li>
        </ol>

        <div class="plan-meta">
          <div class="meta-item"><span>当前版本</span><b>#{{ currentVersion.id || '-' }}</b></div>
          <div class="meta-item"><span>策略 / 求解器</span><b>{{ currentVersion.strategy || '-' }} · {{ currentVersion.solver || '-' }}</b></div>
          <div class="meta-item"><span>按期率</span><b>{{ pct(currentVersion.metrics?.kpis?.on_time_rate) }}</b></div>
          <div class="meta-item"><span>拖期</span><b>{{ currentVersion.metrics?.kpis?.orders_late ?? '-' }} 单</b></div>
          <div class="meta-item"><span>耗时</span><b>{{ num(currentVersion.solve_seconds, 1) }}s</b></div>
        </div>

        <div class="actions">
          <button
            v-for="a in allowedActions"
            :key="a.key"
            class="btn"
            :class="a.danger ? 'danger' : 'primary'"
            :disabled="!!acting"
            @click="act(a.key)"
          >
            <span v-if="acting === a.key" class="spin"></span>
            <AppIcon v-else :name="a.icon" :size="14" />
            {{ a.label }}
          </button>
          <span v-if="!allowedActions.length" class="no-action"><AppIcon name="info" :size="14" />当前状态无可执行操作</span>
        </div>

        <div class="rollback">
          <select v-model="rollbackId" class="input rollback-select">
            <option :value="null" disabled>选择要回滚到的历史版本…</option>
            <option v-for="v in rollbackTargets" :key="v.id" :value="v.id">
              #{{ v.id }} · {{ fmt(v.created_at) }} · {{ v.strategy }} · 按期率 {{ pct(v.metrics?.kpis?.on_time_rate) }}
            </option>
          </select>
          <button class="btn danger" :disabled="rolling || !rollbackId" @click="rollback">
            <span v-if="rolling" class="spin"></span>
            <AppIcon v-else name="history" :size="14" />回滚（克隆为新版本）
          </button>
        </div>

        <div v-if="history.length" class="history">
          <div class="block-title"><AppIcon name="route" :size="13" />审批轨迹</div>
          <div class="tl">
            <div v-for="(h, i) in history" :key="i" class="tl-item reveal" :style="{ '--i': i }">
              <div class="tl-rail">
                <div class="dot" :class="h.status"></div>
                <span v-if="i < history.length - 1" class="tl-line"></span>
              </div>
              <div class="tl-meta">
                <span class="tl-status">{{ statusLabel[h.status] || h.status }}</span>
                <span class="tl-actor"><AppIcon name="user" :size="12" />{{ h.actor }}</span>
                <span class="tl-time">{{ fmt(h.created_at) }}</span>
                <span v-if="h.note" class="tl-note">{{ h.note }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <div class="two-col">
      <!-- 账号管理 -->
      <section v-if="auth.isAdmin" class="card reveal" style="--i: 1">
        <div class="card-head"><h2>账号管理</h2><span class="card-title-sub">仅管理员可见</span></div>
        <div class="tbl-wrap">
          <table class="tbl">
            <thead><tr><th>账号</th><th>姓名</th><th>角色</th><th>状态</th><th>最近登录</th></tr></thead>
            <tbody>
              <tr v-for="u in users" :key="u.username">
                <td class="code">{{ u.username }}</td>
                <td>{{ u.full_name }}</td>
                <td><Pill :tone="u.role === 'admin' ? 'bad' : u.role === 'planner' ? 'info' : 'mute'">{{ ROLE_LABEL[u.role] || u.role }}</Pill></td>
                <td><Pill :tone="u.active ? 'ok' : 'mute'">{{ u.active ? '启用' : '停用' }}</Pill></td>
                <td>{{ fmt(u.last_login) }}</td>
              </tr>
              <tr v-if="!users.length"><td colspan="5" class="empty">暂无账号</td></tr>
            </tbody>
          </table>
        </div>
        <div class="create-form">
          <div class="block-title"><AppIcon name="plus" :size="13" />新建账号</div>
          <div class="grid4">
            <div class="field"><label>账号</label><input v-model="newUser.username" class="input" placeholder="如 zhangsan" /></div>
            <div class="field"><label>口令</label><input v-model="newUser.password" type="password" class="input" placeholder="至少 8 位" /></div>
            <div class="field"><label>姓名</label><input v-model="newUser.full_name" class="input" placeholder="张三" /></div>
            <div class="field">
              <label>角色</label>
              <select v-model="newUser.role" class="input">
                <option value="admin">管理员</option>
                <option value="planner">计划员</option>
                <option value="operator">操作工</option>
                <option value="viewer">访客</option>
              </select>
            </div>
          </div>
          <button class="btn primary create-btn" @click="createUser"><AppIcon name="plus" :size="14" />新建账号</button>
        </div>
      </section>

      <!-- 审计 -->
      <section v-if="auth.isAdmin" class="card reveal" style="--i: 2">
        <div class="card-head"><h2>审计流水</h2><span class="card-title-sub">最近 50 条</span></div>
        <div class="tbl-wrap audit-scroll">
          <table class="tbl">
            <thead><tr><th>时间</th><th>操作人</th><th>角色</th><th>动作</th><th>对象</th></tr></thead>
            <tbody>
              <tr v-for="a in audits" :key="a.id">
                <td>{{ fmt(a.created_at) }}</td>
                <td>{{ a.actor }}</td>
                <td><Pill tone="mute">{{ ROLE_LABEL[a.role] || a.role }}</Pill></td>
                <td class="code">{{ a.action }}</td>
                <td>{{ a.target }}</td>
              </tr>
              <tr v-if="!audits.length"><td colspan="5" class="empty">暂无审计记录</td></tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.admin { display: flex; flex-direction: column; gap: 16px; }
.plan-body { padding: 14px 18px 18px; }

/* 流程步骤条 */
.flow { list-style: none; margin: 0 0 16px; padding: 12px 14px; display: flex; align-items: center;
  background: var(--deep); border: 1px solid var(--line-soft); border-radius: 12px; }
.flow-step { position: relative; display: flex; align-items: center; gap: 8px; flex: 1; }
.flow-step:last-child { flex: none; }
.flow-dot {
  width: 26px; height: 26px; border-radius: 50%; flex: none; display: grid; place-items: center;
  color: var(--text-4); background: var(--panel); border: 1px solid var(--line-strong);
  transition: color 0.3s ease, background 0.3s ease, border-color 0.3s ease, box-shadow 0.3s ease, transform 0.3s var(--ease-spring);
}
.flow-label { font-size: 12px; color: var(--text-4); white-space: nowrap; transition: color 0.3s ease; }
.flow-step.done .flow-dot { color: #fff; background: var(--ok); border-color: var(--ok); }
.flow-step.done .flow-label { color: var(--text-3); }
.flow-step.current .flow-dot {
  color: #fff; background: var(--accent); border-color: var(--accent); transform: scale(1.12);
  box-shadow: 0 0 0 4px var(--accent-ring);
}
.flow-step.current .flow-label { color: var(--text-bright); font-weight: 600; }
.flow-line { flex: 1; height: 2px; margin: 0 12px; border-radius: 2px; background: var(--line-strong); overflow: hidden; }
.flow-line i { display: block; height: 100%; background: var(--ok); transition: width 0.5s var(--ease-out); }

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
.block-title { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--text-4); margin-bottom: 10px; letter-spacing: 0.3px; }
.tl { display: flex; flex-direction: column; }
.tl-item { display: flex; gap: 12px; align-items: stretch; }
.tl-rail { display: flex; flex-direction: column; align-items: center; width: 12px; flex: none; }
.dot {
  width: 9px; height: 9px; border-radius: 50%; margin-top: 5px; background: var(--line-strong); flex: none;
  box-shadow: 0 0 0 3px var(--card);
}
.dot.published { background: var(--ok); } .dot.approved { background: var(--info); }
.dot.submitted { background: var(--warn); } .dot.rejected { background: var(--bad); }
.tl-line { flex: 1; width: 2px; background: var(--line-soft); margin: 2px 0; border-radius: 2px; }
.tl-meta { display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; font-size: 12px; padding: 2px 0 10px; }
.tl-status { color: var(--text-bright); font-weight: 600; }
.tl-actor { color: var(--text-3); display: inline-flex; align-items: center; gap: 4px; }
.tl-time { color: var(--text-4); font-variant-numeric: tabular-nums; }
.tl-note { color: var(--text-4); font-style: italic; }

.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; }
.tbl-wrap { padding: 12px 16px 6px; }
.audit-scroll { max-height: 420px; overflow-y: auto; }
.code { color: var(--code); font-weight: 600; }
.empty { text-align: center; color: var(--text-4); padding: 22px 0 !important; }

.create-form { padding: 4px 16px 16px; border-top: 1px solid var(--line-soft); margin-top: 6px; padding-top: 14px; }
.grid4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
.create-btn { margin-top: 14px; }

@media (max-width: 1100px) {
  .plan-meta { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .two-col { grid-template-columns: 1fr; }
  .grid4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
  .flow { flex-wrap: wrap; gap: 10px; }
  .flow-line { display: none; }
}
</style>
