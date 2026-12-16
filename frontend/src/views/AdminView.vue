<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api, apiError } from '../api'
import { useAuthStore } from '../stores/auth'
import { useDataStore } from '../stores/data'
import { toast } from '../toast'
import { fmt, pct, num } from '../utils'
import Pill from '../components/Pill.vue'

const auth = useAuthStore()
const data = useDataStore()

const plan = ref<any>(null)
const versions = ref<any[]>([])
const users = ref<any[]>([])
const audits = ref<any[]>([])
const rollbackId = ref<number | null>(null)

const newUser = ref({ username: '', password: '', full_name: '', role: 'planner' })

const currentVersion = computed(() => plan.value?.version || {})
const history = computed(() => plan.value?.history || [])
const rollbackTargets = computed(() => versions.value.filter((v) => v.id !== currentVersion.value.id))

const statusLabel: Record<string, string> = {
  ok: '草稿', submitted: '待审批', approved: '已审批', rejected: '已驳回', published: '已发布', archived: '已归档',
}

const allowedActions = computed(() => {
  const s = currentVersion.value.status || 'ok'
  const isAdmin = auth.isAdmin
  const actions: { key: string; label: string }[] = []
  if (s === 'ok' || s === 'rejected') actions.push({ key: 'submit', label: '提交审批' })
  if (s === 'submitted') {
    actions.push({ key: 'approve', label: '审批通过' }, { key: 'reject', label: '驳回' })
    if (isAdmin) actions.push({ key: 'publish', label: '直接发布' })
  }
  if (s === 'approved') actions.push({ key: 'publish', label: '发布计划' })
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
  try {
    await data.planTransition(id, key, `${statusLabel[key] || key}（${auth.role}）`)
    toast(`版本 #${id} ${key} 成功`, 'success')
    await load()
  } catch (e) {
    toast(apiError(e), 'error')
  }
}

async function rollback() {
  if (!rollbackId.value) return toast('请选择要回滚到的版本', 'error')
  try {
    await data.planTransition(rollbackId.value, 'rollback', `回滚至版本 #${rollbackId.value}`)
    toast('回滚成功（已克隆为新版本）', 'success')
    await load()
  } catch (e) {
    toast(apiError(e), 'error')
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

onMounted(load)
</script>

<template>
  <div class="admin">
    <!-- 计划审批 -->
    <section class="card">
      <div class="card-head">
        <h2>计划审批与发布</h2>
        <Pill :tone="currentVersion.status === 'published' ? 'ok' : currentVersion.status === 'submitted' ? 'warn' : currentVersion.status === 'approved' ? 'info' : 'mute'">
          {{ statusLabel[currentVersion.status] || currentVersion.status || '未排产' }}
        </Pill>
      </div>
      <div class="plan-body">
        <div class="plan-meta">
          <div class="meta-item"><span>当前版本</span><b>#{{ currentVersion.id || '-' }}</b></div>
          <div class="meta-item"><span>策略 / 求解器</span><b>{{ currentVersion.strategy || '-' }} · {{ currentVersion.solver || '-' }}</b></div>
          <div class="meta-item"><span>按期率</span><b>{{ pct(currentVersion.metrics?.kpis?.on_time_rate) }}</b></div>
          <div class="meta-item"><span>拖期</span><b>{{ currentVersion.metrics?.kpis?.orders_late ?? '-' }} 单</b></div>
          <div class="meta-item"><span>耗时</span><b>{{ num(currentVersion.solve_seconds, 1) }}s</b></div>
        </div>

        <div class="actions">
          <button v-for="a in allowedActions" :key="a.key" class="btn primary" @click="act(a.key)">{{ a.label }}</button>
        </div>

        <div class="rollback">
          <select v-model="rollbackId" class="input rollback-select">
            <option :value="null" disabled>选择要回滚到的历史版本…</option>
            <option v-for="v in rollbackTargets" :key="v.id" :value="v.id">
              #{{ v.id }} · {{ fmt(v.created_at) }} · {{ v.strategy }} · 按期率 {{ pct(v.metrics?.kpis?.on_time_rate) }}
            </option>
          </select>
          <button class="btn danger" @click="rollback">回滚（克隆为新版本）</button>
        </div>

        <div v-if="history.length" class="history">
          <div class="block-title">审批轨迹</div>
          <div class="tl">
            <div v-for="(h, i) in history" :key="i" class="tl-item">
              <div class="dot" :class="h.status"></div>
              <div class="tl-meta">
                <span class="tl-status">{{ statusLabel[h.status] || h.status }}</span>
                <span class="tl-actor">{{ h.actor }}</span>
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
      <section v-if="auth.isAdmin" class="card">
        <div class="card-head"><h2>账号管理</h2><span class="card-title-sub">仅管理员可见</span></div>
        <div class="tbl-wrap">
          <table class="tbl">
            <thead><tr><th>账号</th><th>姓名</th><th>角色</th><th>状态</th><th>最近登录</th></tr></thead>
            <tbody>
              <tr v-for="u in users" :key="u.username">
                <td class="code">{{ u.username }}</td>
                <td>{{ u.full_name }}</td>
                <td><Pill :tone="u.role === 'admin' ? 'bad' : u.role === 'planner' ? 'info' : 'mute'">{{ u.role }}</Pill></td>
                <td><Pill :tone="u.active ? 'ok' : 'mute'">{{ u.active ? '启用' : '停用' }}</Pill></td>
                <td>{{ fmt(u.last_login) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="create-form">
          <div class="grid4">
            <div class="field"><label>账号</label><input v-model="newUser.username" class="input" /></div>
            <div class="field"><label>口令</label><input v-model="newUser.password" type="password" class="input" /></div>
            <div class="field"><label>姓名</label><input v-model="newUser.full_name" class="input" /></div>
            <div class="field">
              <label>角色</label>
              <select v-model="newUser.role" class="input">
                <option value="admin">admin</option>
                <option value="planner">planner</option>
                <option value="operator">operator</option>
                <option value="viewer">viewer</option>
              </select>
            </div>
          </div>
          <button class="btn primary create-btn" @click="createUser">新建账号</button>
        </div>
      </section>

      <!-- 审计 -->
      <section v-if="auth.isAdmin" class="card">
        <div class="card-head"><h2>审计流水</h2><span class="card-title-sub">最近 50 条</span></div>
        <div class="tbl-wrap">
          <table class="tbl">
            <thead><tr><th>时间</th><th>操作人</th><th>角色</th><th>动作</th><th>对象</th></tr></thead>
            <tbody>
              <tr v-for="a in audits" :key="a.id">
                <td>{{ fmt(a.created_at) }}</td>
                <td>{{ a.actor }}</td>
                <td>{{ a.role }}</td>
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
.plan-meta { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin-bottom: 16px; }
.meta-item { background: var(--deep); border: 1px solid var(--line-soft); border-radius: 10px; padding: 11px 13px; display: flex; flex-direction: column; gap: 4px; }
.meta-item span { color: var(--text-3); font-size: 11px; }
.meta-item b { color: var(--text-bright); font-size: 14px; font-variant-numeric: tabular-nums; }

.actions { display: flex; gap: 10px; flex-wrap: wrap; }
.rollback { display: flex; gap: 10px; margin-top: 14px; }
.rollback-select { flex: 1; }

.history { margin-top: 18px; }
.block-title { font-size: 11px; color: var(--text-4); margin-bottom: 10px; letter-spacing: 0.3px; }
.tl { display: flex; flex-direction: column; }
.tl-item { display: flex; gap: 12px; align-items: flex-start; padding: 7px 0; }
.dot { width: 9px; height: 9px; border-radius: 50%; margin-top: 5px; background: var(--line-strong); flex: none; }
.dot.published { background: var(--ok); } .dot.approved { background: var(--info); }
.dot.submitted { background: var(--warn); } .dot.rejected { background: var(--bad); }
.tl-meta { display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; font-size: 12px; }
.tl-status { color: var(--text-bright); font-weight: 600; }
.tl-actor { color: var(--text-3); } .tl-time { color: var(--text-4); } .tl-note { color: var(--text-4); font-style: italic; }

.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; }
.tbl-wrap { padding: 12px 16px 6px; }
.code { color: var(--code); font-weight: 600; }
.empty { text-align: center; color: var(--text-4); padding: 22px 0 !important; }

.create-form { padding: 0 16px 16px; }
.grid4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
.create-btn { margin-top: 14px; }

@media (max-width: 1100px) {
  .plan-meta { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .two-col { grid-template-columns: 1fr; }
  .grid4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
