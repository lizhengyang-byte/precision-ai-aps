<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useThemeStore } from '../stores/theme'
import { apiError } from '../api'
import AppIcon from '../components/common/AppIcon.vue'

const router = useRouter()
const auth = useAuthStore()
const theme = useThemeStore()

const username = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

const FEATURES = [
  { icon: 'dashboard', title: '有限产能排产', desc: '设备能力矩阵 · 一人多机看管比 · 双日历约束' },
  { icon: 'alert', title: '交付风险预警', desc: '三级交期预警 · 瓶颈识别 · 理论完工日测算' },
  { icon: 'ai', title: '数智员工', desc: '自然语言调度 · 滚动重排 · 计划治理' },
]

async function submit() {
  if (busy.value) return
  error.value = ''
  busy.value = true
  try {
    await auth.login(username.value.trim(), password.value)
    router.push({ name: 'dashboard' })
  } catch (e) {
    error.value = apiError(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="login">
    <button class="theme-fab" title="切换亮暗主题" @click="theme.toggleMode()">
      <AppIcon :name="theme.isDark ? 'sun' : 'moon'" :size="18" />
    </button>

    <!-- 左侧品牌区 -->
    <aside class="hero">
      <div class="hero-grid"></div>
      <div class="hero-glow g1"></div>
      <div class="hero-glow g2"></div>

      <div class="hero-brand">
        <div class="mark">
          <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 3l7 3v5c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z" />
            <path d="M9 12l2 2 4-4" />
          </svg>
        </div>
        <div>
          <h1>精密加工 AI 排产</h1>
          <p>智能排产与进度管控系统</p>
        </div>
      </div>

      <div class="hero-body">
        <h2>多品种小批量车间的<br />排产与交付管控内核</h2>
        <ul class="feats">
          <li v-for="f in FEATURES" :key="f.title">
            <span class="feat-ico"><AppIcon :name="f.icon" :size="18" /></span>
            <div>
              <strong>{{ f.title }}</strong>
              <em>{{ f.desc }}</em>
            </div>
          </li>
        </ul>
      </div>
    </aside>

    <!-- 右侧表单 -->
    <main class="form-side">
      <form class="form-card" @submit.prevent="submit">
        <div class="form-head">
          <h3>欢迎登录</h3>
          <p>使用车间分配的账号进入工作台</p>
        </div>

        <div class="field">
          <label>账号</label>
          <div class="input-wrap">
            <AppIcon name="user" :size="16" class="lead" />
            <input v-model="username" class="input" autocomplete="username" placeholder="请输入账号" required />
          </div>
        </div>
        <div class="field">
          <label>口令</label>
          <div class="input-wrap">
            <AppIcon name="admin" :size="16" class="lead" />
            <input v-model="password" type="password" class="input" autocomplete="current-password" placeholder="请输入口令" required />
          </div>
        </div>

        <div class="msg">{{ error || ' ' }}</div>

        <button class="btn primary submit" :disabled="busy">
          {{ busy ? '登录中…' : '登 录' }}
        </button>

        <p class="hint">账号由车间管理员分配；初始管理员 admin，口令取自部署时的 ADMIN_PASSWORD。</p>
      </form>
    </main>
  </div>
</template>

<style scoped>
.login { display: flex; height: 100vh; overflow: hidden; }

.theme-fab {
  position: fixed; top: 18px; right: 18px; z-index: 20;
  width: 38px; height: 38px; border-radius: 10px; border: 1px solid var(--line);
  background: var(--panel); color: var(--text-3); cursor: pointer; display: grid; place-items: center;
  box-shadow: var(--shadow); transition: all 0.16s ease;
}
.theme-fab:hover { color: var(--accent); border-color: var(--accent); }

/* 品牌区（固定深色） */
.hero {
  position: relative; flex: 1.05; display: flex; flex-direction: column; justify-content: space-between;
  padding: 42px 48px; color: #eaf2ff; overflow: hidden;
  background: linear-gradient(160deg, #0d1830 0%, #0a1120 55%, #0b1a33 100%);
}
.hero-grid {
  position: absolute; inset: 0; opacity: 0.05;
  background-image: linear-gradient(rgba(255,255,255,0.6) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.6) 1px, transparent 1px);
  background-size: 44px 44px;
  -webkit-mask-image: radial-gradient(ellipse at 30% 30%, #000 30%, transparent 70%);
  mask-image: radial-gradient(ellipse at 30% 30%, #000 30%, transparent 70%);
}
.hero-glow { position: absolute; border-radius: 50%; filter: blur(110px); pointer-events: none; }
.g1 { width: 420px; height: 420px; top: -140px; left: -100px; background: rgba(79, 140, 255, 0.35); }
.g2 { width: 360px; height: 360px; bottom: -120px; right: -60px; background: rgba(34, 211, 238, 0.22); }

.hero-brand { display: flex; align-items: center; gap: 14px; position: relative; z-index: 2; }
.mark {
  width: 48px; height: 48px; border-radius: 14px; display: grid; place-items: center; color: #fff;
  background: linear-gradient(135deg, #5a97ff, #3b76e8); box-shadow: 0 10px 26px rgba(79, 140, 255, 0.45);
}
.hero-brand h1 { margin: 0; font-size: 19px; letter-spacing: 0.5px; }
.hero-brand p { margin: 3px 0 0; color: #7c90ad; font-size: 12px; }

.hero-body { position: relative; z-index: 2; }
.hero-body h2 { font-size: 30px; font-weight: 700; line-height: 1.4; margin: 0 0 30px; letter-spacing: 0.5px; }
.feats { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 18px; }
.feats li { display: flex; gap: 14px; align-items: flex-start; }
.feat-ico {
  width: 38px; height: 38px; flex: none; border-radius: 10px; display: grid; place-items: center; color: #7db0ff;
  background: rgba(79, 140, 255, 0.12); border: 1px solid rgba(79, 140, 255, 0.28);
}
.feats strong { display: block; font-size: 14px; font-weight: 600; }
.feats em { display: block; font-style: normal; font-size: 12px; color: #7c90ad; margin-top: 3px; }

/* 表单区 */
.form-side { flex: 1; display: grid; place-items: center; padding: 32px; background: var(--bg); }
.form-card { width: min(380px, 92vw); display: flex; flex-direction: column; gap: 16px; }
.form-head h3 { margin: 0; font-size: 22px; font-weight: 700; color: var(--text-bright); letter-spacing: 0.3px; }
.form-head p { margin: 6px 0 4px; color: var(--text-3); font-size: 13px; }

.input-wrap { position: relative; }
.input-wrap .lead { position: absolute; left: 12px; top: 50%; transform: translateY(-50%); color: var(--text-4); pointer-events: none; }
.input-wrap .input { padding-left: 36px; }

.msg { color: var(--bad-soft); font-size: 12px; min-height: 18px; }
.submit { width: 100%; justify-content: center; padding: 11px; font-size: 14px; border-radius: 10px; }
.hint { margin: 0; color: var(--text-4); font-size: 11px; line-height: 1.7; }

@media (max-width: 900px) {
  .hero { display: none; }
}
</style>
