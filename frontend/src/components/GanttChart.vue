<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts/core'
import { CustomChart } from 'echarts/charts'
import { DataZoomComponent, GridComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import type { Assignment, Machine, Order } from '../types'

echarts.use([CustomChart, DataZoomComponent, GridComponent, TooltipComponent, CanvasRenderer])

const props = defineProps<{
  assignments: Assignment[]
  machines: Machine[]
  orders: Order[]
}>()

const emit = defineEmits<{ (e: 'report', id: number): void }>()

const el = ref<HTMLDivElement>()
let chart: ReturnType<typeof echarts.init> | null = null

const PRIORITY: Record<number, string> = { 3: '#f26b6b', 2: '#f5b544', 1: '#4f8cff' }

function colorOf(a: Assignment, priority: number) {
  if (a.status === 'done') return '#34d399'
  if (a.status === 'doing') return '#22d3ee'
  return PRIORITY[priority] || '#4f8cff'
}

interface Pt {
  assignment: Assignment
  machineIdx: number
  start: number
  end: number
  color: string
}

function render() {
  if (!el.value) return
  if (!chart) chart = echarts.init(el.value)

  const machines = props.machines
  const as = props.assignments
  const prio: Record<string, number> = {}
  props.orders.forEach((o) => (prio[o.code] = o.priority))
  const idx: Record<string, number> = {}
  machines.forEach((m, i) => (idx[m.code] = i))

  if (!as.length || !machines.length) {
    chart.clear()
    return
  }

  const pts: Pt[] = as
    .filter((a) => idx[a.machine_code] !== undefined)
    .map((a) => ({
      assignment: a,
      machineIdx: idx[a.machine_code],
      start: +new Date(a.start),
      end: +new Date(a.end),
      color: colorOf(a, prio[a.order_code] || a.priority || 1),
    }))

  const tmin = Math.min(...pts.map((p) => p.start))
  const tmax = Math.max(...pts.map((p) => p.end))
  const pad = Math.max((tmax - tmin) * 0.03, 3600000)

  chart.setOption(
    {
      backgroundColor: 'transparent',
      animationDuration: 400,
      grid: { left: 108, right: 24, top: 34, bottom: 52, containLabel: false },
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(13, 22, 38, 0.97)',
        borderColor: '#2b3d5c',
        borderWidth: 1,
        textStyle: { color: '#e6edf7', fontSize: 12 },
        padding: [10, 12],
        formatter: (params: any) => {
          const p = pts[params.dataIndex]
          if (!p) return ''
          const a = p.assignment
          return `<div style="font-weight:600;margin-bottom:4px">${a.order_code} · ${a.op_name}</div>` +
            `<div style="color:#9fb3cd">设备 ${a.machine_code} · 人员 ${a.operator_code}</div>` +
            `<div style="color:#9fb3cd">${a.start.replace('T', ' ').slice(0, 16)} → ${a.end.replace('T', ' ').slice(0, 16)}</div>` +
            `<div style="color:#9fb3cd">数量 ${a.quantity} · 状态 ${a.status}${a.frozen ? ' · 已冻结' : ''}</div>`
        },
      },
      xAxis: {
        type: 'time',
        min: tmin - pad,
        max: tmax + pad,
        axisLine: { lineStyle: { color: '#223049' } },
        axisLabel: { color: '#8ea3bf', fontSize: 10, formatter: '{MM}-{dd} {HH}:{mm}' },
        splitLine: { show: true, lineStyle: { color: '#1b2740' } },
      },
      yAxis: {
        type: 'category',
        data: machines.map((m) => m.code),
        axisLine: { lineStyle: { color: '#223049' } },
        axisLabel: { color: '#cfe2ff', fontSize: 11, fontWeight: 600 },
        axisTick: { show: false },
      },
      dataZoom: [
        {
          type: 'slider', xAxisIndex: 0, height: 18, bottom: 8,
          borderColor: '#223049', backgroundColor: '#0f1a2b',
          fillerColor: 'rgba(79,140,255,0.14)', textStyle: { color: '#8ea3bf', fontSize: 10 },
        },
        { type: 'inside', xAxisIndex: 0 },
      ],
      series: [
        {
          type: 'custom',
          clip: true,
          renderItem: (params: any, api: any) => {
            const p = pts[params.dataIndex]
            if (!p) return null
            const catIdx = api.value(0)
            const start = api.coord([api.value(1), catIdx])
            const end = api.coord([api.value(2), catIdx])
            const height = api.size([0, 1])[1] * 0.52
            const y = start[1] - height / 2
            const w = Math.max(end[0] - start[0], 2)
            return {
              type: 'group',
              children: [
                {
                  type: 'rect',
                  shape: { x: start[0], y, width: w, height, r: 3 },
                  style: { fill: p.color, stroke: 'rgba(0,0,0,0.28)', lineWidth: 1 },
                },
              ],
            }
          },
          data: pts.map((p) => [p.machineIdx, p.start, p.end]),
          encode: { x: [1, 2], y: 0 },
        },
      ],
    },
    true,
  )

  chart.off('click')
  chart.on('click', (params: any) => {
    const p = pts[params.dataIndex]
    if (p) emit('report', p.assignment.id)
  })
}

function resize() {
  chart?.resize()
}

onMounted(() => {
  render()
  window.addEventListener('resize', resize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resize)
  chart?.dispose()
  chart = null
})

watch(() => [props.assignments, props.machines, props.orders], render, { deep: true })
</script>

<template>
  <div class="gantt-host">
    <div ref="el" class="gantt-chart"></div>
    <div v-if="!assignments.length" class="gantt-empty">暂无排产结果，点击上方「开始排产」。</div>
  </div>
</template>

<style scoped>
.gantt-host { position: relative; width: 100%; }
.gantt-chart { width: 100%; height: 380px; }
.gantt-empty {
  position: absolute; inset: 0; display: grid; place-items: center;
  color: var(--muted); font-size: 13px; pointer-events: none;
}
@media (max-width: 760px) {
  .gantt-chart { height: 300px; }
}
</style>
