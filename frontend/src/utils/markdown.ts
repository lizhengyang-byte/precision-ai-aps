// 极简 Markdown 渲染器（对话气泡用）
// 目标：把数智员工回复里的标题/列表/表格/代码/强调渲染成 HTML，同时**绝对不**执行原始 HTML。
// 做法：先整体转义，再按块级语法切分，行内语法只做白名单替换；链接仅允许 http(s)/相对路径。

const ESCAPES: Record<string, string> = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
}

export function escapeHtml(text: string): string {
  return text.replace(/[&<>"']/g, (c) => ESCAPES[c])
}

function safeUrl(url: string): string {
  const u = url.trim()
  if (/^(https?:\/\/|\/|#)/i.test(u)) return u
  return ''
}

/** 行内语法：代码 > 链接 > 粗体 > 斜体 > 删除线（代码片段用占位符保护，避免被后续规则改写） */
function inline(raw: string): string {
  const codes: string[] = []
  let text = escapeHtml(raw).replace(/`([^`\n]+)`/g, (_m, code: string) => {
    codes.push(`<code>${code}</code>`)
    return `\u0000${codes.length - 1}\u0000`
  })

  text = text.replace(/\[([^\]\n]+)\]\(([^)\s]+)\)/g, (_m, label: string, url: string) => {
    const href = safeUrl(url.replace(/&amp;/g, '&'))
    return href ? `<a href="${href}" target="_blank" rel="noopener noreferrer">${label}</a>` : label
  })
  text = text.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>')
  text = text.replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>')
  text = text.replace(/~~([^~\n]+)~~/g, '<del>$1</del>')

  return text.replace(/\u0000(\d+)\u0000/g, (_m, i: string) => codes[Number(i)] ?? '')
}

const FENCE = /^```\s*([\w+-]*)\s*$/
const HEADING = /^(#{1,6})\s+(.*)$/
const HR = /^\s*(-{3,}|\*{3,}|_{3,})\s*$/
const QUOTE = /^>\s?(.*)$/
const BULLET = /^(\s*)([-*+])\s+(.*)$/
const ORDERED = /^(\s*)(\d+)[.)]\s+(.*)$/
const TABLE_SEP = /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/

function splitRow(line: string): string[] {
  return line
    .trim()
    .replace(/^\|/, '')
    .replace(/\|$/, '')
    .split('|')
    .map((c) => c.trim())
}

function count(text: string, token: string): number {
  return text.split(token).length - 1
}

/**
 * 流式输出时补齐「还没写完」的标记，避免半截语法以源码形式闪一下。
 * 只补行内粗体/行内代码/围栏代码块，其余（表格、列表）天然可增量渲染。
 */
export function healMarkdown(source: string): string {
  let text = source
  if (count(text, '```') % 2 === 1) text += '\n```'
  if (count(text, '**') % 2 === 1) text += '**'
  const withoutFences = text.replace(/```[\s\S]*?```/g, '')
  if (count(withoutFences, '`') % 2 === 1) text += '`'
  return text
}

export function renderMarkdown(source: string): string {
  if (!source) return ''
  const lines = source.replace(/\r\n?/g, '\n').split('\n')
  const out: string[] = []
  let i = 0

  while (i < lines.length) {
    const line = lines[i]

    // 代码块（流式输出时可能还没收尾，到结尾为止都算代码块）
    const fence = line.match(FENCE)
    if (fence) {
      const lang = fence[1] ? ` class="lang-${escapeHtml(fence[1])}"` : ''
      const body: string[] = []
      i++
      while (i < lines.length && !FENCE.test(lines[i])) body.push(lines[i++])
      if (i < lines.length) i++ // 吃掉收尾的 ```
      out.push(`<pre${lang}><code>${escapeHtml(body.join('\n'))}</code></pre>`)
      continue
    }

    if (!line.trim()) {
      i++
      continue
    }

    const heading = line.match(HEADING)
    if (heading) {
      const level = Math.min(heading[1].length + 1, 6) // h1 留给页面标题
      out.push(`<h${level}>${inline(heading[2])}</h${level}>`)
      i++
      continue
    }

    if (HR.test(line)) {
      out.push('<hr />')
      i++
      continue
    }

    // 表格：表头 + 分隔行
    if (line.includes('|') && i + 1 < lines.length && TABLE_SEP.test(lines[i + 1])) {
      const head = splitRow(line)
      i += 2
      const rows: string[][] = []
      while (i < lines.length && lines[i].includes('|') && lines[i].trim()) rows.push(splitRow(lines[i++]))
      const th = head.map((c) => `<th>${inline(c)}</th>`).join('')
      const tb = rows
        .map((r) => `<tr>${head.map((_h, idx) => `<td>${inline(r[idx] ?? '')}</td>`).join('')}</tr>`)
        .join('')
      out.push(`<div class="md-table"><table><thead><tr>${th}</tr></thead><tbody>${tb}</tbody></table></div>`)
      continue
    }

    if (QUOTE.test(line)) {
      const body: string[] = []
      while (i < lines.length) {
        const q = lines[i].match(QUOTE)
        if (!q) break
        body.push(inline(q[1]))
        i++
      }
      out.push(`<blockquote>${body.join('<br />')}</blockquote>`)
      continue
    }

    // 列表（支持一级缩进嵌套）
    if (BULLET.test(line) || ORDERED.test(line)) {
      const items: string[] = []
      let ordered = ORDERED.test(line) && !BULLET.test(line)
      const listTag = ordered ? 'ol' : 'ul'
      while (i < lines.length) {
        const cur = lines[i]
        const b = cur.match(BULLET)
        const o = cur.match(ORDERED)
        const m = b || o
        if (!m) {
          // 列表项的续行（缩进文本）并入上一项
          if (items.length && cur.trim() && /^\s{2,}/.test(cur)) {
            items[items.length - 1] += `<br />${inline(cur.trim())}`
            i++
            continue
          }
          break
        }
        const nested = m[1].length >= 2
        const html = inline(m[3])
        if (nested && items.length) items[items.length - 1] += `<${b ? 'ul' : 'ol'}><li>${html}</li></${b ? 'ul' : 'ol'}>`
        else items.push(`<li>${html}</li>`)
        i++
      }
      out.push(`<${listTag}>${items.join('')}</${listTag}>`)
      continue
    }

    // 段落：连续普通行合并，保留换行
    const para: string[] = []
    while (i < lines.length) {
      const cur = lines[i]
      if (!cur.trim() || FENCE.test(cur) || HEADING.test(cur) || HR.test(cur) || QUOTE.test(cur) ||
        BULLET.test(cur) || ORDERED.test(cur) ||
        (cur.includes('|') && i + 1 < lines.length && TABLE_SEP.test(lines[i + 1]))) break
      para.push(inline(cur))
      i++
    }
    out.push(`<p>${para.join('<br />')}</p>`)
  }

  return out.join('')
}
