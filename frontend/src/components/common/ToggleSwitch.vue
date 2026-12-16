<script setup lang="ts">
import AppIcon from './AppIcon.vue'

const props = withDefaults(
  defineProps<{ modelValue: boolean; disabled?: boolean; label?: string }>(),
  { disabled: false, label: '' },
)
const emit = defineEmits<{ (e: 'update:modelValue', v: boolean): void }>()

function toggle() {
  if (props.disabled) return
  emit('update:modelValue', !props.modelValue)
}
</script>

<template>
  <button
    type="button"
    class="switch"
    :class="{ on: modelValue }"
    role="switch"
    :aria-checked="modelValue"
    :aria-label="label || undefined"
    :disabled="disabled"
    @click="toggle"
  >
    <span class="switch-thumb"><AppIcon v-if="modelValue" name="check" :size="10" :stroke="3" /></span>
  </button>
</template>

<style scoped>
.switch {
  position: relative; width: 38px; height: 22px; flex: none; padding: 0; cursor: pointer;
  border-radius: 999px; border: 1px solid var(--line-strong); background: var(--deep);
  transition: background 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
}
.switch:hover { border-color: var(--accent); }
.switch.on {
  background: linear-gradient(180deg, var(--accent), var(--accent-soft));
  border-color: transparent;
  box-shadow: 0 4px 12px var(--accent-ring);
}
.switch:disabled { opacity: 0.5; cursor: not-allowed; }
.switch-thumb {
  position: absolute; top: 2px; left: 2px; width: 16px; height: 16px; border-radius: 50%;
  background: #fff; display: grid; place-items: center; color: var(--accent-soft);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
  transition: transform 0.26s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.switch.on .switch-thumb { transform: translateX(16px); }
.switch:active .switch-thumb { transform: scale(0.9); }
.switch.on:active .switch-thumb { transform: translateX(16px) scale(0.9); }
</style>
