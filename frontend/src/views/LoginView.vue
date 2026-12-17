<script setup lang="ts">
import { computed, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { getPaletteColorByNumber, mixColor } from '@/sa/color';
import { useAuthStore } from '@/store/modules/auth';
import { useThemeStore } from '@/store/modules/theme';
import { apiError } from '../api';

defineOptions({ name: 'LoginView' });

const router = useRouter();
const auth = useAuthStore();
const theme = useThemeStore();

const formRef = ref<InstanceType<typeof import('naive-ui').NForm> | null>(null);
const busy = ref(false);
const error = ref('');

const model = reactive({
  username: '',
  password: ''
});

const rules = {
  username: [{ required: true, message: '请输入账号', trigger: ['input', 'blur'] }],
  password: [{ required: true, message: '请输入口令', trigger: ['input', 'blur'] }]
};

// 主题色波纹背景：亮色用主题色、暗色用 600 阶更沉稳
const bgThemeColor = computed(() =>
  theme.darkMode ? getPaletteColorByNumber(theme.themeColor, 600) : theme.themeColor
);

// 页面底色：白与主题色按亮/暗比例混合，波纹融入背景
const bgColor = computed(() => {
  const COLOR_WHITE = '#ffffff';
  const ratio = theme.darkMode ? 0.5 : 0.2;
  return mixColor(COLOR_WHITE, theme.themeColor, ratio);
});

async function handleSubmit() {
  if (busy.value) return;
  try {
    await formRef.value?.validate();
  } catch {
    return;
  }
  error.value = '';
  busy.value = true;
  try {
    await auth.login(model.username.trim(), model.password);
    // 按路径跳转：auth 路由由守卫在首次导航时懒注册，按名字在此时尚不可解析
    router.push('/dashboard');
  } catch (e) {
    error.value = apiError(e);
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <div class="relative size-full min-h-screen flex-center overflow-hidden" :style="{ backgroundColor: bgColor }">
    <WaveBg :theme-color="bgThemeColor" />
    <NCard :bordered="false" class="relative z-4 w-auto rd-12px shadow-md">
      <div class="w-400px lt-sm:w-300px">
        <header class="flex-y-center justify-between">
          <SystemLogo class="size-64px lt-sm:size-48px" />
          <div class="i-flex-col items-end min-w-0">
            <h3 class="m-0 text-20px text-primary font-600 lt-sm:text-17px">精密加工 AI 排产</h3>
            <span class="mt-2px text-12px text-base-text/60 lt-sm:text-11px">智能排产与进度管控系统</span>
          </div>
          <ThemeSchemaSwitch
            :theme-schema="theme.themeScheme"
            :show-tooltip="false"
            class="text-20px lt-sm:text-18px"
            @switch="theme.toggleThemeScheme"
          />
        </header>

        <main class="pt-24px">
          <h3 class="m-0 text-18px text-primary font-medium">欢迎登录</h3>
          <p class="m-0 mt-4px text-13px text-base-text/60">使用车间分配的账号进入工作台</p>

          <div class="pt-24px">
            <NForm ref="formRef" :model="model" :rules="rules" size="large" :show-label="false" @keyup.enter="handleSubmit">
              <NFormItem path="username">
                <NInput v-model:value="model.username" autocomplete="username" placeholder="账号" clearable />
              </NFormItem>
              <NFormItem path="password">
                <NInput
                  v-model:value="model.password"
                  type="password"
                  show-password-on="click"
                  autocomplete="current-password"
                  placeholder="口令"
                />
              </NFormItem>

              <Transition name="fade" mode="out-in">
                <NAlert v-if="error" type="error" :bordered="false" class="mb-16px rd-8px">
                  {{ error }}
                </NAlert>
              </Transition>

              <NButton
                type="primary"
                size="large"
                round
                block
                :loading="busy"
                :disabled="busy"
                @click="handleSubmit"
              >
                {{ busy ? '登录中…' : '登 录' }}
              </NButton>

              <p class="m-0 mt-16px text-12px text-base-text/50 lh-1.7">
                账号由车间管理员分配；初始管理员 admin，口令取自部署时的 ADMIN_PASSWORD。
              </p>
            </NForm>
          </div>
        </main>
      </div>
    </NCard>
  </div>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
