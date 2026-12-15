<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { apiError } from '../api'

const router = useRouter()
const auth = useAuthStore()

const username = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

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
    <div class="orb orb-a"></div>
    <div class="orb orb-b"></div>

    <form class="login-card" @submit.prevent="submit">
      <div class="brand">
        <div class="mark">APS</div>
        <div>
          <h1>精密加工 AI 排产</h1>
          <p>智能排产与进度管控系统</p>
        </div>
      </div>

      <div class="field">
        <label>账号</label>
        <input v-model="username" class="input" autocomplete="username" placeholder="请输入账号" required />
      </div>
      <div class="field">
        <label>口令</label>
        <input v-model="password" type="password" class="input" autocomplete="current-password" placeholder="请输入口令" required />
      </div>

      <div class="msg">{{ error || ' ' }}</div>

      <button class="btn primary submit" :disabled="busy">{{ busy ? '登录中…' : '登录' }}</button>

      <p class="hint">账号由车间管理员分配；初始管理员 admin，口令取自部署时的 ADMIN_PASSWORD。</p>
    </form>
  </div>
</template>

<style scoped>
.login { position: relative; height: 100vh; display: grid; place-items: center; overflow: hidden; }
.orb { position: absolute; border-radius: 50%; filter: blur(90px); opacity: 0.5; pointer-events: none; }
.orb-a { width: 460px; height: 460px; top: -120px; left: -80px; background: #2f5bb8; }
.orb-b { width: 420px; height: 420px; bottom: -140px; right: -60px; background: #0e6f86; }

.login-card {
  position: relative; width: min(400px, 92vw); z-index: 1;
  background: linear-gradient(180deg, rgba(23, 36, 58, 0.9), rgba(16, 27, 45, 0.9));
  border: 1px solid var(--line); border-radius: 18px; padding: 30px 30px 26px;
  box-shadow: 0 30px 70px rgba(0, 0, 0, 0.5); display: flex; flex-direction: column; gap: 14px;
}
.brand { display: flex; align-items: center; gap: 14px; margin-bottom: 8px; }
.mark {
  width: 46px; height: 46px; border-radius: 13px; display: grid; place-items: center;
  font-weight: 700; color: #fff; font-size: 15px;
  background: linear-gradient(135deg, #5a97ff, #3a6fe0); box-shadow: 0 8px 22px rgba(79, 140, 255, 0.4);
}
.brand h1 { margin: 0; font-size: 19px; letter-spacing: 0.5px; }
.brand p { margin: 3px 0 0; color: var(--muted); font-size: 12px; }
.msg { color: var(--bad); font-size: 12px; min-height: 18px; }
.submit { width: 100%; justify-content: center; padding: 11px; font-size: 14px; }
.hint { margin: 0; color: var(--faint); font-size: 11px; line-height: 1.6; }
</style>
