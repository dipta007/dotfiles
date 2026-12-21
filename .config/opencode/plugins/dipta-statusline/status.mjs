import { execFile } from "node:child_process"
import { promisify } from "node:util"

const run = promisify(execFile)

export async function gitStatus(directory) {
  try {
    const { stdout } = await run("git", ["--no-optional-locks", "status", "--porcelain=v1", "--branch"], {
      cwd: directory, timeout: 2500, env: { ...process.env, LC_ALL: "C" },
    })
    const [head, change] = stdout.split("\n", 2)
    const branch = head.replace(/^## (No commits yet on |Initial commit on )?/, "").split("...")[0]
    return { branch: branch.startsWith("HEAD (") ? "HEAD" : branch, dirty: Boolean(change) }
  } catch {
    return undefined
  }
}

function tokens(n) {
  if (n >= 1e6) return `${Number((n / 1e6).toFixed(2))}M`
  return n >= 1000 ? `${Math.floor(n / 1000)}k` : String(n)
}

export function usage(messages, boundary, limit) {
  if (!(limit > 0)) return
  const end = boundary ? messages.findIndex(m => m.id === boundary) : messages.length
  for (let i = end - 1; i >= 0; i--) {
    const m = messages[i]
    if (m.type === "compaction" && m.status === "completed") return
    if (m.type !== "assistant" || !m.tokens) continue
    const t = m.tokens
    const used = t.input + t.output + t.reasoning + t.cache.read + t.cache.write
    if (!(used > 0)) return
    const left = Math.max(0, limit - used)
    const percent = Math.max(0, 100 - Math.round(100 * used / limit))
    const filled = Math.round(7 * percent / 100)
    return { percent, counts: `${tokens(left)}/${tokens(limit)} left`, bar: "█".repeat(filled) + "░".repeat(7 - filled) }
  }
}

function cells(text) {
  if (typeof Bun !== "undefined") return Bun.stringWidth(text)
  return [...text].reduce((n, c) => n + (c.codePointAt(0) > 65535 ? 2 : 1), 0)
}

export function layout({ clock, model, effort, project, branch, dirty, context }, width) {
  const part = (text, tone = "base") => ({ text: text.replace(/[\x00-\x1f\x7f]/g, " "), tone })
  const fields = []
  function insert(index, ...group) {
    const cost = group.reduce((n, item) => n + cells(item.text), fields.length ? 3 : 0)
    if (cost > width) return false
    fields.splice(index, 0, group)
    width -= cost
    return true
  }

  const remaining = context && part(`${context.percent}% left`)
  const showContext = remaining && insert(0, remaining)
  const hasModel = model && insert(0, part(`🤖 ${model}`, "accent"))
  const pos = hasModel ? 1 : 0
  if (project) {
    const folder = part(`📁 ${project}`)
    const dot = dirty ? [part(" ●", "warning")] : []
    if (!branch || !insert(pos, folder, part(` @ ${branch}`, "accent"), ...dot)) insert(pos, folder, ...dot)
  }
  if (hasModel && effort) insert(1, part(effort, "muted"))
  if (clock) insert(0, part(`🕐 ${clock}`))
  if (showContext) {
    const tone = context.percent <= 15 ? "critical" : context.percent <= 35 ? "warning" : "good"
    const bar = part(`🧠 ${context.bar} `, tone)
    if (cells(bar.text) <= width) {
      fields.at(-1).unshift(bar)
      width -= cells(bar.text)
    }
    if (cells(context.counts) + 3 <= width + " left".length) {
      remaining.text = `${context.percent}%`
      fields.push([part(context.counts, "muted")])
    }
  }
  return fields.flatMap((group, i) => i ? [part(" · ", "muted"), ...group] : group)
}
