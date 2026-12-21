import { Plugin } from "@opencode/plugin/tui"
import { createEffect, createRoot } from "solid-js"
import { execFile, type ChildProcess } from "node:child_process"
import { basename } from "node:path"
import { setTimeout as delay } from "node:timers/promises"

const tmux = "/opt/homebrew/bin/tmux"
const notifier = "/opt/homebrew/bin/terminal-notifier"

function preview(text: string | undefined, fallback: string) {
  const line = text?.replace(/[\s\p{Cc}\u202a-\u202e\u2066-\u2069]+/gu, " ").trim()
  if (!line || /password|passphrase|secret|api[ _-]?key|access[ _-]?key|private key|token|bearer |authorization:|cookie:|sk-[\w-]{12}|gh[pousr]_|github_pat_|https?:\/\/\S+[:@?]\S+|[\w+/=-]{40}/i.test(line)) return fallback
  const chars = Array.from(line.slice(0, 282))
  return chars.length > 140 ? chars.slice(0, 139).join("") + "…" : line
}

function answer(ctx: Plugin.Context, id: string) {
  const messages = ctx.data.session.message.list(id)
  let i = messages.length - 1
  if (messages[i]?.type === "idle") i--
  for (; i >= 0; i--) {
    const message = messages[i]
    if (message.type === "idle" || message.type === "user") return
    if (message.type === "assistant") return message.content.findLast(part => part.type === "text")?.text
  }
}

function paneLabel(pane: string) {
  return new Promise<string | undefined>(resolve => {
    execFile(tmux, ["display-message", "-p", "-t", pane, "#S\t#W"], { timeout: 1500 }, (error, output) => {
      if (error) return resolve(undefined)
      const [session, window] = output.trimEnd().split("\t")
      resolve(session && window ? `${session} - ${window}` : undefined)
    })
  })
}

function focus(pane?: string) {
  execFile("/usr/bin/open", ["-b", "com.mitchellh.ghostty"], { timeout: 3000 }, () => {})
  if (!pane) return
  const args = ["switch-client", "-t", pane, ";", "select-window", "-t", pane, ";", "select-pane", "-t", pane]
  execFile(tmux, args, { timeout: 3000 }, () => {})
}

function plainBanner(title: string, subtitle: string, fallback: string) {
  const script = "on run argv\ndisplay notification (item 3 of argv) with title (item 1 of argv) subtitle (item 2 of argv)\nend run"
  execFile("/usr/bin/osascript", ["-e", script, title, subtitle, fallback], { timeout: 5000 }, () => {})
}

export default Plugin.define({
  id: "dipta.notifications",
  setup(ctx) {
    const { session, location } = ctx.data
    const pane = process.env.TMUX_PANE?.match(/^%\d+$/)?.[0]
    const pending = new Set<string>()
    const runs = new Map<string, "local" | "viewed">()
    const [, update] = ctx.storage.store("recent", { initial: { ids: [] as string[] } })
    let active: { child: ChildProcess; key: string } | undefined
    const requests = new Set<string>()
    let closed = false
    let generation = 0

    // Only the submitting TUI sees the pending prompt before the server echoes its ID.
    const stop = createRoot(dispose => {
      createEffect(() => {
        const route = ctx.ui.router.current()
        if (route.type !== "session") return
        for (const item of session.pending.list(route.sessionID)) {
          if (item.type === "user") pending.add(item.id)
        }
      })
      return dispose
    })

    function trackVisible(root: string) {
      const route = ctx.ui.router.current()
      if (route.type === "session" && session.root(route.sessionID) === root && !runs.has(root)) {
        runs.set(root, "viewed")
      }
    }

    function dismiss(key: string) {
      requests.delete(key)
      if (active?.key !== key) return
      active.child.kill()
      active = undefined
    }

    async function show(id: string, key: string, text: string | undefined, fallback: string, request = false) {
      const root = session.root(id)
      if (request) trackVisible(root)
      const run = runs.get(root)
      const info = session.get(root)
      if (!run || !info || info.parentID) return
      const body = preview(text, fallback)
      if (request) {
        if (requests.has(key)) return
        requests.add(key)
        await delay(80)
      }
      const stale = () => closed || (request && !requests.has(key))
      // Tabs can be shared. Give the sender priority, then claim once under the TUI storage lock.
      if (run === "viewed") await delay(200)
      if (stale()) return
      let claimed = false
      await update(draft => {
        if (draft.ids.includes(key)) return
        draft.ids = [...draft.ids.slice(-127), key]
        claimed = true
      })
      if (!claimed || stale()) return
      const ticket = ++generation
      const ref = info.location
      const project = basename(ref.directory) || "OpenCode"
      const [label] = await Promise.all([
        pane ? paneLabel(pane) : undefined,
        location.vcs.info(ref) ? undefined : Promise.race([location.vcs.sync(ref).catch(() => {}), delay(1500)]),
      ])
      if (stale() || ticket !== generation) return
      const branch = location.vcs.info(ref)?.branch.current
      const title = `🖥️ ${preview(label || project, "OpenCode")}`
      const subtitle = `📁 ${preview(branch ? `${project} @ ${branch}` : project, "OpenCode")}`
      const terminalAlert = () => ctx.attention.notify({ title: `${title} · ${subtitle}`, message: body, sound: false })
      if (process.platform !== "darwin") return terminalAlert()
      active?.child.kill()
      const args = ["-title", title, "-subtitle", subtitle, "-group", `opencode-${pane ?? process.pid}`, "-action", "Open", "-timeout", "300"]
      const child = execFile(notifier, args, { timeout: 305000 }, (error, output) => {
        if (active?.child !== child || closed) return
        active = undefined
        if (error?.code === "ENOENT") plainBanner(title, subtitle, fallback)
        if (error?.code === 3 || error?.code === 4) void terminalAlert()
        if (!error && ["Open", "@ACTIONCLICKED"].includes(output.trim())) focus(pane)
      })
      active = { child, key }
      child.stdin?.on("error", () => {})
      child.stdin?.end(body)
    }

    const dispose = [
      ctx.data.on("session.execution.started", ({ data }) => trackVisible(data.sessionID)),
      ctx.data.on("session.inbox.enqueued", ({ data }) => {
        if (pending.has(data.inboxID)) runs.set(data.sessionID, "local")
      }),
      ctx.data.on("session.inbox.delivered", ({ data }) => pending.delete(data.inboxID)),
      ctx.data.on("session.inbox.cancelled", ({ data }) => pending.delete(data.inboxID)),
      ctx.data.on("form.cancelled", ({ data }) => dismiss(data.id)),
      ctx.data.on("form.replied", ({ data }) => dismiss(data.id)),
      ctx.data.on("permission.replied", ({ data }) => dismiss(data.requestID)),
      ctx.data.on("session.execution.failed", ({ data }) => {
        if (runs.delete(data.sessionID)) void ctx.attention.notify({ message: "Session failed", sound: false })
      }),
      ctx.data.on("session.execution.interrupted", ({ data }) => runs.delete(data.sessionID)),
      ctx.data.on("session.execution.succeeded", ({ id, data: { sessionID } }) => {
        if (!runs.has(sessionID) || session.get(sessionID)?.parentID) return
        if (session.family(sessionID).some(child => session.get(child)?.parentID === sessionID && session.status(child) === "running")) return
        void show(sessionID, id, answer(ctx, sessionID), "✅ Task complete").catch(() => {})
        runs.delete(sessionID)
      }),
      ctx.data.on("form.created", ({ data: { form } }) => {
        if (form.metadata?.kind !== "question") {
          if (runs.has(session.root(form.sessionID))) void ctx.attention.notify({ message: "Input needs response", sound: false })
          return
        }
        const field = form.fields[0]
        const question = !field || field.type === "external" || field.hidden ? undefined : field.description || field.title
        void show(form.sessionID, form.id, question, "🚨 Needs your input", true).catch(() => {})
      }),
      ctx.data.on("permission.asked", ({ data }) => {
        const action = /^[a-z][a-z0-9._-]{0,48}$/i.test(data.action) ? `🚨 Allow ${data.action}?` : undefined
        void show(data.sessionID, data.id, action, "🚨 Permission needed", true).catch(() => {})
      }),
    ]
    return () => {
      closed = true
      stop()
      dispose.forEach(off => off())
      active?.child.kill()
    }
  },
})
