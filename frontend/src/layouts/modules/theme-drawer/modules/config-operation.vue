<script setup lang="ts">
import { computed, ref } from 'vue';
import { $t } from '@/locales';
import { useThemeStore } from '@/store/modules/theme';

defineOptions({
  name: 'ConfigOperation'
});

const themeStore = useThemeStore();

const targetRef = ref<HTMLTextAreaElement | null>(null);

async function handleCopy() {
  const text = targetRef.value?.value ?? getClipboardText();

  try {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(text);
      window.$message?.success($t('theme.configOperation.copySuccessMsg'));
    } else {
      // 降级：选择文本后由用户手动复制
      targetRef.value?.select();
      document.execCommand('copy');
      window.$message?.success($t('theme.configOperation.copySuccessMsg'));
    }
  } catch {
    window.$message?.error($t('theme.configOperation.copyFailedMsg'));
  }
}

function getClipboardText() {
  const reg = /"\w+":/g;

  const json = themeStore.settingsJson;

  return json.replace(reg, match => match.replace(/"/g, ''));
}

function handleReset() {
  themeStore.resetStore();

  setTimeout(() => {
    window.$message?.success($t('theme.configOperation.resetSuccessMsg'));
  }, 50);
}

const dataClipboardText = computed(() => getClipboardText());
</script>

<template>
  <div class="w-full flex justify-between">
    <textarea ref="targetRef" v-model="dataClipboardText" class="absolute opacity-0 -z-1" />
    <NButton type="error" ghost @click="handleReset">{{ $t('theme.configOperation.resetConfig') }}</NButton>
    <NButton type="primary" @click="handleCopy">{{ $t('theme.configOperation.copyConfig') }}</NButton>
  </div>
</template>

<style scoped></style>
