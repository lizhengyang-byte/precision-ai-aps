<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts/core'
import { CustomChart, LineChart } from 'echarts/charts'
import { DataZoomComponent, GridComponent, TooltipComponent, MarkLineComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import type { Assignment, Machine, Order } from '../types'
import { useThemeStore } from '../store/modules/theme'

echarts.use([CustomChart, LineChart, DataZoomComponent, GridComponent, TooltipComponent, MarkLineComponent, CanvasRenderer])

const themeStore = useThemeStore()

const props = defineProps<{
  assignments: Assignment[]
  machines: Machine[]
  orders: Order[]
}>()

const emit = defineEmits<{ (e: 'report', id: number): void }>()

const el = ref<HTMLDivElement>()
const zoomMode = ref<'all' | 'today' | 'next3'>('all')
let chart: ReturnType<typeof echarts.init> | null = null
let pts: Pt[] = []
let range = { min: 0, max: 0 }

interface Pt {
  assignment: Assignment
  machineIdx: number
  start: number
  end: number
  color: string
  priority: number
  workshop: string
}

/** 十六进制颜色与白色混合，得到条形顶部的提亮色 */
function lighten(hex: string, ratio: number): string {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex.trim())
  if (!m) return hex
  const n = parseInt(m[1], 16)
  const ch = (c: number) => Math.round(c + (255 - c) * ratio)
  return `rgb(${ch((n >> 16) & 255)}, ${ch((n >> 8) & 255)}, ${ch(n & 255)})`
}

/** 十六进制颜色转 rgba 字符串（用于淡底色/高亮圈） */
function withAlpha(hex: string, alpha: number): string {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex.trim())
  if (!m) return hex
  const n = parseInt(m[1], 16)
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`
}

/** 读取主题色（直接消费主题 store 的具体色值，避免 getComputedStyle 对 rgb(var()) 的解析差异） */
function readTheme() {
  const dark = themeStore.darkMode
  const c = themeStore.themeColors
  return {
    axisLine: dark ? '#22324e' : '#e1e8f2',
    splitLine: dark ? '#1a2740' : '#ecf0f7',
    axisLabel: dark ? '#92a6c2' : '#64748b',
    yLabel: dark ? '#c4d2e8' : '#3d4c64',
    title: dark ? '#f3f7ff' : '#101827',
    sub: dark ? '#92a6c2' : '#64748b',
    faint: dark ? '#64778f' : '#94a3b8',
    panel: dark ? '#0e192b' : '#ffffff',
    border: dark ? '#22324e' : '#e1e8f2',
    dataZoomBg: dark ? '#0c1525' : '#edf1f8',
    filler: withAlpha(c.primary, dark ? 0.14 : 0.1),
    band: dark ? '#0c1525' : '#edf1f8',
    now: c.error,
    accent: c.primary,
    ok: c.success,
    warn: c.warning,
    bad: c.error,
    info: c.info,
  }
}

type Theme = ReturnType<typeof readTheme>

function colorOf(a: Assignment, priority: number, T: Theme) {
  if (a.status === 'done') return T.ok
  if (a.status === 'doing') return T.info
  return priority >= 3 ? T.bad : priority === 2 ? T.warn : T.accent
}

const STATUS_LABEL: Record<string, string> = { done: '已完工', doing: '执行中', planned: '已排产' }
const PRIORITY_LABEL: Record<number, string> = { 3: '加急', 2: '常规', 1: '低优先' }

function render() {
  if (!el.value) return
  if (!chart) chart = echarts.init(el.value)
  const T = readTheme()
  const machines = props.machines
  const as = props.assignments
  const prio: Record<string, number> = {}
  props.orders.forEach((o) => (prio[o.code] = o.priority))
  const idx: Record<string, number> = {}
  machines.forEach((m, i) => (idx[m.code] = i))

  if (!as.length || !machines.length) {
    chart.clear()
    pts = []
    return
  }

  pts = as
    .filter((a) => idx[a.machine_code] !== undefined)
    .map((a) => {
      const priority = prio[a.order_code] || a.priority || 1
      return {
        assignment: a,
        machineIdx: idx[a.machine_code],
        start: +new Date(a.start),
        end: +new Date(a.end),
        color: colorOf(a, priority, T),
        priority,
        workshop: machines[idx[a.machine_code]]?.workshop || '',
      }
    })

  const tmin = Math.min(...pts.map((p) => p.start))
  const tmax = Math.max(...pts.map((p) => p.end))
  const pad = Math.max((tmax - tmin) * 0.03, 3600000)
  range = { min: tmin - pad, max: tmax + pad }

  // 车间分组：每组首台设备的索引与长度，用于左侧色条与斑马底纹
  const groups: { from: number; to: number; name: string }[] = []
  machines.forEach((m, i) => {
    const last = groups[groups.length - 1]
    if (last && last.name === (m.workshop || '未分组')) last.to = i
    else groups.push({ from: i, to: i, name: m.workshop || '未分组' })
  })

  const now = Date.now()
  const showNow = now >= range.min && now <= range.max

  const option: any = {
    backgroundColor: 'transparent',
    animationDuration: 450,
    animationEasing: 'cubicOut',
    grid: { left: 112, right: 24, top: 30, bottom: 56, containLabel: false },
    tooltip: {
      trigger: 'item',
      backgroundColor: T.panel,
      borderColor: T.border,
      borderWidth: 1,
      textStyle: { color: T.title, fontSize: 12 },
      padding: [11, 13],
      extraCssText: 'border-radius:10px;box-shadow:0 18px 44px rgba(0,0,0,.35);',
      formatter: (params: any) => {
        if (params.seriesId !== 'bars') return ''
        const p = pts[params.dataIndex]
        if (!p) return ''
        const a = p.assignment
        const done = Math.min(a.good_qty || 0, a.quantity)
        const ratio = a.quantity ? Math.round((done / a.quantity) * 100) : 0
        const row = (k: string, v: string) =>
          `<div style="display:flex;justify-content:space-between;gap:18px;color:${T.sub};line-height:1.75"><span>${k}</span><span style="color:${T.title};font-weight:500">${v}</span></div>`
        return (
          `<div style="display:flex;align-items:center;gap:7px;font-weight:650;margin-bottom:6px">` +
          `<i style="width:9px;height:9px;border-radius:3px;background:${p.color};display:inline-block"></i>${a.order_code} · ${a.op_name}</div>` +
          row('设备 / 人员', `${a.machine_code} · ${a.operator_code}`) +
          row('开始', a.start.replace('T', ' ').slice(0, 16)) +
          row('结束', a.end.replace('T', ' ').slice(0, 16)) +
          row('数量', `${a.quantity} 件${done ? `（已报 ${done}，${ratio}%）` : ''}`) +
          row('状态', `${STATUS_LABEL[a.status] || a.status}${a.frozen ? ' · 已冻结' : ''} · ${PRIORITY_LABEL[p.priority] || ''}`) +
          `<div style="margin-top:7px;padding-top:6px;border-top:1px dashed ${T.border};color:${T.faint};font-size:11px">点击工序条可直接报工</div>`
        )
      },
    },
    xAxis: {
      type: 'time',
      min: range.min,
      max: range.max,
      axisLine: { lineStyle: { color: T.axisLine } },
      axisLabel: { color: T.axisLabel, fontSize: 10, formatter: '{MM}-{dd} {HH}:{mm}', hideOverlap: true },
      splitLine: { show: true, lineStyle: { color: T.splitLine } },
    },
    yAxis: {
      type: 'category',
      data: machines.map((m) => m.code),
      axisLine: { lineStyle: { color: T.axisLine } },
      axisLabel: { color: T.yLabel, fontSize: 11, fontWeight: 600 },
      axisTick: { show: false },
    },
    dataZoom: [
      {
        type: 'slider',
        xAxisIndex: 0,
        height: 18,
        bottom: 8,
        borderColor: T.axisLine,
        backgroundColor: T.dataZoomBg,
        fillerColor: T.filler,
        handleStyle: { color: T.accent, borderColor: T.accent },
        moveHandleStyle: { color: T.accent },
        textStyle: { color: T.axisLabel, fontSize: 10 },
      },
      { type: 'inside', xAxisIndex: 0 },
    ],
    series: [
      // 车间分组：斑马底纹 + 左侧色条
      {
        id: 'bands',
        type: 'custom',
        silent: true,
        clip: false,
        z: 1,
        renderItem: (params: any, api: any) => {
          const gi = api.value(0)
          const g = groups[gi]
          if (!g) return null
          const band = api.size([0, 1])[1]
          const top = api.coord([0, g.from])[1] - band / 2
          const bottom = api.coord([0, g.to])[1] + band / 2
          const { x, width } = params.coordSys
          const odd = gi % 2 === 1
          return {
            type: 'group',
            children: [
              {
                type: 'rect',
                shape: { x, y: top, width, height: bottom - top },
                style: { fill: T.band, opacity: odd ? 0.5 : 0.16 },
              },
              {
                type: 'rect',
                shape: { x: x - 6, y: top + 1, width: 3, height: Math.max(bottom - top - 2, 1), r: 2 },
                style: { fill: T.accent, opacity: odd ? 0.9 : 0.45 },
              },
            ],
          }
        },
        data: groups.map((_, i) => [i]),
        encode: { y: 0 },
      },
      // 工序条
      {
        id: 'bars',
        type: 'custom',
        clip: true,
        z: 3,
        cursor: 'pointer',
        renderItem: (params: any, api: any) => {
          const p = pts[params.dataIndex]
          if (!p) return null
          const catIdx = api.value(0)
          const start = api.coord([api.value(1), catIdx])
          const end = api.coord([api.value(2), catIdx])
          const band = api.size([0, 1])[1]
          const height = Math.max(band * 0.56, 4)
          const y = start[1] - height / 2
          const w = Math.max(end[0] - start[0], 3)
          const a = p.assignment
          const done = Math.min(a.good_qty || 0, a.quantity)
          const ratio = a.quantity ? done / a.quantity : 0
          const children: any[] = [
            {
              type: 'rect',
              shape: { x: start[0], y, width: w, height, r: Math.min(4, height / 2) },
              style: {
                fill: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                  { offset: 0, color: lighten(p.color, 0.2) },
                  { offset: 1, color: p.color },
                ]),
                shadowBlur: 6,
                shadowColor: 'rgba(0,0,0,0.22)',
                shadowOffsetY: 2,
              },
            },
          ]
          // 已报工进度：条形底部叠加一层深色
          if (ratio > 0) {
            children.push({
              type: 'rect',
              shape: { x: start[0], y: y + height - 3, width: Math.max(w * ratio, 2), height: 3, r: 1.5 },
              style: { fill: 'rgba(255,255,255,0.85)' },
            })
          }
          // 冻结工序：左端白色锚点
          if (a.frozen) {
            children.push({
              type: 'circle',
              shape: { cx: start[0] + 4, cy: start[1], r: 2 },
              style: { fill: '#fff' },
            })
          }
          // 条形够宽时显示工序名
          if (w > 64 && height >= 10) {
            children.push({
              type: 'text',
              style: {
                text: w > 130 ? `${a.order_code} ${a.op_name}` : a.op_name,
                x: start[0] + (a.frozen ? 10 : 6),
                y: start[1],
                fill: 'rgba(255,255,255,0.96)',
                fontSize: Math.min(10, height - 3),
                fontWeight: 600,
                textVerticalAlign: 'middle',
                truncate: { outerWidth: w - 14, ellipsis: '…' },
              },
            })
          }
          return { type: 'group', children }
        },
        data: pts.map((p) => [p.machineIdx, p.start, p.end]),
        encode: { x: [1, 2], y: 0 },
      },
      // 悬浮高亮层：只在鼠标进出时局部更新，不触发整图重绘
      {
        id: 'hover',
        type: 'custom',
        silent: true,
        clip: true,
        z: 5,
        renderItem: (params: any, api: any) => {
          const catIdx = api.value(0)
          const start = api.coord([api.value(1), catIdx])
          const end = api.coord([api.value(2), catIdx])
          const band = api.size([0, 1])[1]
          const height = Math.max(band * 0.56, 4) + 3
          const w = Math.max(end[0] - start[0], 3) + 2
          const color = api.value(3)
          return {
            type: 'rect',
            shape: { x: start[0] - 1, y: start[1] - height / 2, width: w, height, r: 5 },
            style: {
              fill: color,
              stroke: 'rgba(255,255,255,0.92)',
              lineWidth: 1.5,
              shadowBlur: 18,
              shadowColor: color,
            },
          }
        },
        data: [],
        encode: { x: [1, 2], y: 0 },
      },
      // 现在时间线
      {
        id: 'now',
        type: 'line',
        silent: true,
        z: 4,
        data: [],
        markLine: showNow
          ? {
              silent: true,
              symbol: 'none',
              lineStyle: { color: T.now, type: 'dashed', width: 1.5 },
              label: {
                show: true,
                formatter: '现在',
                color: '#fff',
                backgroundColor: T.now,
                padding: [2, 6],
                borderRadius: 4,
                fontSize: 10,
                position: 'end',
              },
              data: [{ xAxis: now }],
            }
          : undefined,
      },
    ],
  }

  chart.setOption(option, true)
  applyZoom(zoomMode.value, false)

  chart.off('click')
  chart.off('mouseover')
  chart.off('mouseout')
  chart.off('globalout')
  chart.on('click', (params: any) => {
    if (params.seriesId !== 'bars') return
    const p = pts[params.dataIndex]
    if (p) emit('report', p.assignment.id)
  })
  chart.on('mouseover', (params: any) => {
    if (params.seriesId !== 'bars') return
    const p = pts[params.dataIndex]
    if (p) chart?.setOption({ series: [{ id: 'hover', data: [[p.machineIdx, p.start, p.end, p.color]] }] })
  })
  const clearHover = () => chart?.setOption({ series: [{ id: 'hover', data: [] }] })
  chart.on('mouseout', clearHover)
  chart.on('globalout', clearHover)
}

/** 缩放预设：全部 / 今天 / 未来 3 天 */
function applyZoom(mode: 'all' | 'today' | 'next3', animate = true) {
  zoomMode.value = mode
  if (!chart) return
  const H = 3600000
  let start = range.min
  let end = range.max
  if (mode === 'today') {
    const d = new Date()
    d.setHours(0, 0, 0, 0)
    start = Math.max(range.min, d.getTime() - 2 * H)
    end = Math.min(range.max, d.getTime() + 26 * H)
  } else if (mode === 'next3') {
    start = Math.max(range.min, Date.now() - 4 * H)
    end = Math.min(range.max, Date.now() + 72 * H)
  }
  if (end <= start) {
    start = range.min
    end = range.max
  }
  chart.dispatchAction({ type: 'dataZoom', dataZoomIndex: [0, 1], startValue: start, endValue: end })
  void animate
}

function resize() {
  chart?.resize()
}

function onThemeChange() {
  render()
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
watch(() => [themeStore.darkMode, themeStore.themeColors], onThemeChange)

const empty = computed(() => !props.assignments.length)
</script>

<template>
  <div class="gantt-host">
    <div class="gantt-tools">
      <div class="zoom-seg" role="group" aria-label="时间范围">
        <button :class="{ on: zoomMode === 'all' }" @click="applyZoom('all')">全部</button>
        <button :class="{ on: zoomMode === 'today' }" @click="applyZoom('today')">今天</button>
        <button :class="{ on: zoomMode === 'next3' }" @click="applyZoom('next3')">未来 3 天</button>
      </div>
      <span class="gantt-tip"><SvgIcon icon="info" class="text-13px" />点击工序条报工 · 滚轮缩放 · 拖拽平移</span>
    </div>
    <div ref="el" class="gantt-chart"></div>
    <div v-if="empty" class="gantt-empty">
      <SvgIcon icon="inbox" class="text-34px" />
      <span>暂无排产结果，点击上方「开始排产」</span>
    </div>
  </div>
</template>

<style scoped>
.gantt-host { position: relative; width: 100%; }
.gantt-tools {
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding: 4px 10px 2px; flex-wrap: wrap;
}
.zoom-seg {
  display: inline-flex; gap: 2px; padding: 3px; border-radius: 9px;
  background: var(--deep); border: 1px solid var(--line-soft);
}
.zoom-seg button {
  font: inherit; font-size: 11.5px; padding: 4px 11px; border: none; border-radius: 6px; cursor: pointer;
  background: transparent; color: var(--text-3);
  transition: color 0.15s ease, background 0.2s ease, box-shadow 0.2s ease;
}
.zoom-seg button:hover { color: var(--text-bright); }
.zoom-seg button.on { background: var(--panel); color: var(--accent); font-weight: 600; box-shadow: var(--shadow-xs); }
.gantt-tip { display: inline-flex; align-items: center; gap: 5px; color: var(--text-4); font-size: 11px; }
.gantt-chart { width: 100%; height: 400px; }
.gantt-empty {
  position: absolute; inset: 36px 0 0; display: flex; flex-direction: column; gap: 10px;
  align-items: center; justify-content: center; color: var(--text-3); font-size: 13px; pointer-events: none;
}
@media (max-width: 760px) {
  .gantt-chart { height: 320px; }
}
</style>
