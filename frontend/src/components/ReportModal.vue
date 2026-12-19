<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { Assignment } from '../types'
import { fmt } from '../utils'
import { useDataStore } from '@/store/modules/data'
import { apiError } from '../api'
import { toast } from '../toast'

const props = defineProps<{ assignment: Assignment | null }>()
const emit = defineEmits<{ (e: 'close'): void; (e: 'saved'): void }>()

const data = useDataStore()
const good = ref(0)
const scrap = ref(0)
const minutes = ref<number | null>(null)
const saving = ref(false)
const pendingReport = ref<{ assignmentId: number; good: number; scrap: number; minutes?: number; key: string } | null>(null)

function reportKey(assignmentId: number) {
  if (pendingReport.value?.assignmentId === assignmentId) return pendingReport.value.key
  const random = globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`
  return `web-report-${assignmentId}-${random}`
}

watch(
  () => props.assignment?.id,
  () => {
    pendingReport.value = null
  },
)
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

const total = computed(() => (Number(good.value) || 0) + (Number(scrap.value) || 0))
const remain = computed(() => Math.max(
  (props.assignment?.quantity || 0) - (props.assignment?.good_qty || 0) - (props.assignment?.scrap_qty || 0),
  0,
))
const overQty = computed(() => total.value > remain.value)
const progressPct = computed(() => {
  const q = props.assignment?.quantity || 0
  if (!q) return 0
  return Math.min(Math.round(((props.assignment?.good_qty || 0) / q) * 100), 100)
})

async function submit() {
  if (!props.assignment || saving.value || overQty.value || total.value <= 0) return
  const request = pendingReport.value?.assignmentId === props.assignment.id ? pendingReport.value : {
    assignmentId: props.assignment.id,
    good: Number(good.value) || 0,
    scrap: Number(scrap.value) || 0,
    minutes: minutes.value ?? undefined,
    key: reportKey(props.assignment.id),
  }
  pendingReport.value = request
  saving.value = true
  try {
    await data.report(request.assignmentId, request.good, request.scrap, {
      actual_minutes: request.minutes,
      idempotency_key: request.key,
    })
    pendingReport.value = null
    toast('报工已记录', 'success')
    emit('saved')
    emit('close')
  } catch (e) {
    toast(apiError(e), 'error')
  } finally {
    saving.value = false
  }
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape' && props.assignment) emit('close')
}
onMounted(() => document.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => document.removeEventListener('keydown', onKeydown))
</script>

<template>
  <transition name="fade">
    <div v-if="assignment" class="mask" @click.self="emit('close')">
      <transition name="scale" appear>
        <div class="modal" role="dialog" aria-modal="true" aria-label="工序报工">
          <div class="head">
            <h3><SvgIcon icon="clipboard" class="text-17px" />工序报工</h3>
            <button class="x" aria-label="关闭" @click="emit('close')"><SvgIcon icon="close" class="text-15px" /></button>
          </div>

          <div class="meta">
            <div class="row"><span>订单 / 工序</span><b>{{ assignment.order_code }} · {{ assignment.op_name }}</b></div>
            <div class="row"><span>设备 / 人员</span><b>{{ assignment.machine_code }} · {{ assignment.operator_code }}</b></div>
            <div class="row"><span>计划时间</span><b>{{ fmt(assignment.start) }} → {{ fmt(assignment.end) }}</b></div>
            <div class="row"><span>数量</span><b>计划 {{ assignment.quantity }} 件 · 已报工 {{ assignment.good_qty }} 件 · {{ assignment.status }}</b></div>
            <div class="bar">
              <i :style="{ width: progressPct + '%' }"></i>
            </div>
          </div>

          <div class="grid2">
            <div class="field">
              <label for="rp-good">本次良品数量</label>
              <input id="rp-good" v-model.number="good" type="number" min="0" class="input" />
            </div>
            <div class="field">
              <label for="rp-scrap">本次报废数量</label>
              <input id="rp-scrap" v-model.number="scrap" type="number" min="0" class="input" />
            </div>
          </div>

          <div class="field" style="margin-top: 12px">
            <label for="rp-min">实际工时（分钟，可选）</label>
            <input id="rp-min" v-model.number="minutes" type="number" min="0" placeholder="留空则不计" class="input" />
          </div>

          <div class="summary" :class="{ over: overQty }">
            <span>本次合计 <b>{{ total }}</b> 件</span>
            <span>剩余待报 <b>{{ remain }}</b> 件</span>
            <span v-if="overQty" class="over-tip"><SvgIcon icon="alert" class="text-13px" />超出剩余数量</span>
          </div>

          <div class="actions">
            <button class="btn ghost" @click="emit('close')">取消</button>
            <button class="btn primary" :disabled="saving" @click="submit">
              <span v-if="saving" class="spin"></span>
              {{ saving ? '提交中…' : '提交报工' }}
            </button>
          </div>
        </div>
      </transition>
    </div>
  </transition>
</template>

<style scoped>
.mask {
  position: fixed; inset: 0; z-index: 90; background: rgba(4, 8, 16, 0.62);
  display: grid; place-items: center; backdrop-filter: blur(6px);
}
.modal {
  width: min(460px, 94vw); background: var(--panel); border: 1px solid var(--line);
  border-radius: 18px; padding: 20px; box-shadow: var(--shadow-pop);
}
.head { display: flex; justify-content: space-between; align-items: center; }
.head h3 { margin: 0; font-size: 15px; color: var(--text-bright); display: inline-flex; align-items: center; gap: 8px; }
.head h3 :deep(svg) { color: var(--accent); }
.x {
  width: 28px; height: 28px; border-radius: 8px; border: none; background: transparent;
  color: var(--text-3); cursor: pointer; display: grid; place-items: center;
  transition: background 0.15s ease, color 0.15s ease, transform 0.2s var(--ease-spring);
}
.x:hover { background: color-mix(in srgb, var(--bad) 12%, transparent); color: var(--bad-soft); transform: rotate(90deg); }
.meta {
  margin: 14px 0; padding: 12px 13px; background: var(--deep); border: 1px solid var(--line-soft);
  border-radius: 11px; display: flex; flex-direction: column; gap: 7px;
}
.row { display: flex; justify-content: space-between; gap: 12px; font-size: 12px; }
.row span { color: var(--text-3); flex: none; }
.row b { color: var(--text-bright); text-align: right; font-weight: 500; }
.bar { height: 5px; border-radius: 3px; background: var(--line-soft); overflow: hidden; margin-top: 3px; }
.bar i {
  display: block; height: 100%; border-radius: 3px;
  background: linear-gradient(90deg, var(--accent), var(--ok));
  transition: width 0.5s var(--ease-out);
}
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.summary {
  display: flex; align-items: center; gap: 16px; margin-top: 14px; padding: 9px 12px;
  border-radius: 9px; font-size: 12px; color: var(--text-3);
  background: var(--accent-wash); border: 1px solid var(--accent-ring);
}
.summary b { color: var(--text-bright); font-variant-numeric: tabular-nums; }
.summary.over { background: color-mix(in srgb, var(--bad) 9%, transparent); border-color: color-mix(in srgb, var(--bad) 30%, transparent); }
.over-tip { display: inline-flex; align-items: center; gap: 4px; margin-left: auto; color: var(--bad-soft); font-weight: 600; }
.actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 18px; }
@media (max-width: 480px) { .grid2 { grid-template-columns: 1fr; } }
</style>
