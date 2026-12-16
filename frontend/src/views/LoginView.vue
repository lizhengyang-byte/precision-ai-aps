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
const showPwd = ref(false)
const error = ref('')
const busy = ref(false)

const FEATURES = [
  { icon: 'factory', title: '有限产能排产', desc: '设备能力矩阵 · 一人多机看管比 · 双日历约束' },
  { icon: 'alert', title: '交付风险预警', desc: '三级交期预警 · 瓶颈识别 · 理论完工日测算' },
  { icon: 'ai', title: '数智员工', desc: '自然语言调度 · 滚动重排 · 计划治理' },
]

const STATS = [
  { value: '34', unit: '台', label: '设备接入' },
  { value: '32', unit: '人', label: '技能矩阵' },
  { value: '<1', unit: 'min', label: '单次重排' },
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

function toggleTheme(e: MouseEvent) {
  theme.toggleMode({ x: e.clientX, y: e.clientY })
}
</script>

<template>
  <div class="login">
    <button class="theme-fab" title="切换亮暗主题" @click="toggleTheme">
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
          <li v-for="(f, i) in FEATURES" :key="f.title" class="reveal" :style="{ '--i': i + 1 }">
            <span class="feat-ico"><AppIcon :name="f.icon" :size="18" /></span>
            <div>
              <strong>{{ f.title }}</strong>
              <em>{{ f.desc }}</em>
            </div>
          </li>
        </ul>
      </div>

      <div class="hero-foot">
        <div v-for="s in STATS" :key="s.label" class="stat">
          <b>{{ s.value }}<small>{{ s.unit }}</small></b>
          <span>{{ s.label }}</span>
        </div>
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
          <label for="lg-user">账号</label>
          <div class="input-wrap">
            <AppIcon name="user" :size="16" class="lead" />
            <input id="lg-user" v-model="username" class="input" autocomplete="username" placeholder="请输入账号" required />
          </div>
        </div>
        <div class="field">
          <label for="lg-pwd">口令</label>
          <div class="input-wrap">
            <AppIcon name="lock" :size="16" class="lead" />
            <input
              id="lg-pwd"
              v-model="password"
              :type="showPwd ? 'text' : 'password'"
              class="input"
              autocomplete="current-password"
              placeholder="请输入口令"
              required
            />
            <button type="button" class="eye" :aria-label="showPwd ? '隐藏口令' : '显示口令'" @click="showPwd = !showPwd">
              <AppIcon :name="showPwd ? 'eyeOff' : 'eye'" :size="16" />
            </button>
          </div>
        </div>

        <transition name="fade">
          <div v-if="error" class="msg"><AppIcon name="alert" :size="14" />{{ error }}</div>
        </transition>

        <button class="btn primary submit" :disabled="busy">
          <span v-if="busy" class="spin"></span>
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
  box-shadow: var(--shadow); transition: color 0.16s ease, border-color 0.16s ease, background 0.16s ease;
}
.theme-fab :deep(svg) { transition: transform 0.4s cubic-bezier(0.34, 1.56, 0.64, 1); }
.theme-fab:hover { color: var(--accent); border-color: var(--accent); }
.theme-fab:hover :deep(svg) { transform: rotate(45deg); }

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
.g1 { width: 420px; height: 420px; top: -140px; left: -100px; background: rgba(79, 140, 255, 0.35); animation: float 14s ease-in-out infinite; }
.g2 { width: 360px; height: 360px; bottom: -120px; right: -60px; background: rgba(34, 211, 238, 0.22); animation: float 18s ease-in-out infinite reverse; }

.hero-brand { display: flex; align-items: center; gap: 14px; position: relative; z-index: 2; }
.mark {
  width: 48px; height: 48px; border-radius: 14px; display: grid; place-items: center; color: #fff;
  background: linear-gradient(135deg, #5a97ff, #3b76e8);
  box-shadow: 0 10px 26px rgba(79, 140, 255, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.25);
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
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), background 0.2s ease;
}
.feats li:hover .feat-ico { transform: scale(1.12) rotate(-6deg); background: rgba(79, 140, 255, 0.22); }
.feats strong { display: block; font-size: 14px; font-weight: 600; }
.feats em { display: block; font-style: normal; font-size: 12px; color: #7c90ad; margin-top: 3px; }

.hero-foot { position: relative; z-index: 2; display: flex; gap: 34px; }
.stat { display: flex; flex-direction: column; gap: 3px; }
.stat b { font-size: 22px; font-weight: 700; color: #eaf2ff; font-variant-numeric: tabular-nums; letter-spacing: 0.3px; }
.stat b small { font-size: 12px; font-weight: 500; color: #7c90ad; margin-left: 3px; }
.stat span { font-size: 11px; color: #6f83a3; }

/* 表单区 */
.form-side { flex: 1; display: grid; place-items: center; padding: 32px; background: var(--bg); }
.form-card {
  width: min(380px, 92vw); display: flex; flex-direction: column; gap: 16px;
  animation: rise 0.5s var(--ease-out) both;
}
.form-head h3 { margin: 0; font-size: 22px; font-weight: 700; color: var(--text-bright); letter-spacing: 0.3px; }
.form-head p { margin: 6px 0 4px; color: var(--text-3); font-size: 13px; }

.input-wrap { position: relative; }
.input-wrap .lead { position: absolute; left: 12px; top: 50%; transform: translateY(-50%); color: var(--text-4); pointer-events: none; transition: color 0.16s ease; }
.input-wrap:focus-within .lead { color: var(--accent); }
.input-wrap .input { padding-left: 36px; padding-right: 36px; }
.eye {
  position: absolute; right: 8px; top: 50%; transform: translateY(-50%);
  width: 26px; height: 26px; border: none; border-radius: 7px; background: transparent;
  color: var(--text-4); cursor: pointer; display: grid; place-items: center; padding: 0;
  transition: color 0.15s ease, background 0.15s ease;
}
.eye:hover { color: var(--accent); background: var(--accent-wash); }

.msg {
  display: flex; align-items: center; gap: 6px; color: var(--bad-soft); font-size: 12px;
  padding: 8px 10px; border-radius: 8px;
  background: color-mix(in srgb, var(--bad) 9%, transparent);
  border: 1px solid color-mix(in srgb, var(--bad) 28%, transparent);
}
.submit { width: 100%; justify-content: center; padding: 11px; font-size: 14px; border-radius: 10px; }
.hint { margin: 0; color: var(--text-4); font-size: 11px; line-height: 1.7; }

@media (max-width: 900px) {
  .hero { display: none; }
}
</style>
