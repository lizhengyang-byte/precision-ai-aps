<script setup lang="ts">
import { ref, watch } from 'vue'
import type { Assignment } from '../types'
import { fmt } from '../utils'
import { useDataStore } from '../stores/data'
import { apiError } from '../api'
import { toast } from '../toast'

const props = defineProps<{ assignment: Assignment | null }>()
const emit = defineEmits<{ (e: 'close'): void; (e: 'saved'): void }>()

const data = useDataStore()
const good = ref(0)
const scrap = ref(0)
const minutes = ref<number | null>(null)
const saving = ref(false)

watch(
  () => props.assignment,
  (a) => {
    if (a) {
      good.value = Math.max(a.quantity - a.good_qty, 0)
      scrap.value = 0
      minutes.value = null
    }
  },
)

async function submit() {
  if (!props.assignment || saving.value) return
  saving.value = true
  try {
    await data.report(props.assignment.id, Number(good.value) || 0, Number(scrap.value) || 0, {
      actual_minutes: minutes.value ?? undefined,
    })
    toast('报工已记录', 'success')
    emit('saved')
    emit('close')
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <transition name="fade">
    <div v-if="assignment" class="mask" @click.self="emit('close')">
      <div class="modal">
        <div class="head">
          <h3>工序报工</h3>
          <button class="x" @click="emit('close')">✕</button>
        </div>

        <div class="meta">
          <div class="row"><span>订单 / 工序</span><b>{{ assignment.order_code }} · {{ assignment.op_name }}</b></div>
          <div class="row"><span>设备 / 人员</span><b>{{ assignment.machine_code }} · {{ assignment.operator_code }}</b></div>
          <div class="row"><span>计划时间</span><b>{{ fmt(assignment.start) }} → {{ fmt(assignment.end) }}</b></div>
          <div class="row"><span>数量</span><b>计划 {{ assignment.quantity }} 件 · 已报工 {{ assignment.good_qty }} 件 · {{ assignment.status }}</b></div>
        </div>

        <div class="grid2">
          <div class="field">
            <label>本次良品数量</label>
            <input v-model.number="good" type="number" min="0" class="input" />
          </div>
          <div class="field">
            <label>本次报废数量</label>
            <input v-model.number="scrap" type="number" min="0" class="input" />
          </div>
        </div>

        <div class="field" style="margin-top: 12px">
          <label>实际工时（分钟，可选）</label>
          <input v-model.number="minutes" type="number" min="0" placeholder="留空则不计" class="input" />
        </div>

        <div class="actions">
          <button class="btn ghost" @click="emit('close')">取消</button>
          <button class="btn primary" :disabled="saving" @click="submit">{{ saving ? '提交中…' : '提交报工' }}</button>
        </div>
      </div>
    </div>
  </transition>
</template>

<style scoped>
.mask { position: fixed; inset: 0; z-index: 90; background: rgba(4, 8, 16, 0.62); display: grid; place-items: center; backdrop-filter: blur(4px); }
.modal {
  width: min(440px, 94vw); background: var(--panel); border: 1px solid var(--line);
  border-radius: 16px; padding: 20px; box-shadow: var(--shadow-pop);
}
.head { display: flex; justify-content: space-between; align-items: center; }
.head h3 { margin: 0; font-size: 15px; }
.x { background: transparent; border: none; color: var(--muted); font-size: 14px; cursor: pointer; }
.meta { margin: 14px 0; padding: 12px; background: var(--deep); border: 1px solid var(--line-soft); border-radius: 10px; display: flex; flex-direction: column; gap: 7px; }
.row { display: flex; justify-content: space-between; gap: 12px; font-size: 12px; }
.row span { color: var(--text-3); flex: none; }
.row b { color: var(--text-bright); text-align: right; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 18px; }
@media (max-width: 480px) { .grid2 { grid-template-columns: 1fr; } }
</style>
