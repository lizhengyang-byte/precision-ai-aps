/**
 * v-tip 指令：轻量文字提示（纯 CSS，零依赖）
 *   <button v-tip="'刷新数据'">…</button>
 *   <span v-tip.bottom="'底部提示'">…</span>
 * 全局样式见 styles.css 的 [data-tip] 规则。
 */
import type { Directive, DirectiveBinding } from 'vue'

function apply(el: HTMLElement, binding: DirectiveBinding<string>) {
  const text = binding.value
  if (!text) {
    el.removeAttribute('data-tip')
    el.removeAttribute('data-tip-place')
    return
  }
  el.setAttribute('data-tip', text)
  if (binding.arg) el.setAttribute('data-tip-place', binding.arg)
}

export const tip: Directive<HTMLElement, string> = {
  mounted: apply,
  updated: apply,
}
