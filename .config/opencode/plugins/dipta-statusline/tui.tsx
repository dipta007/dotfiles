import { Plugin } from "@opencode/plugin/tui"
import { createEffect, createMemo, createSignal, For, onCleanup } from "solid-js"
import { basename } from "node:path"
import { gitStatus, layout, usage } from "./status.mjs"

export default Plugin.define({
  id: "dipta.statusline",
  setup(ctx) {
    return ctx.ui.slot({
      after: "prompt.footer",
      render(props) {
        const [width, setWidth] = createSignal(0)
        const [clock, setClock] = createSignal("")
        const [git, setGit] = createSignal<{ branch: string; dirty: boolean }>()
        const session = () => props.sessionID ? ctx.data.session.get(props.sessionID) : undefined
        const location = () => session()?.location ?? ctx.location ?? ctx.data.location.default()
        const directory = createMemo(() => location().directory)
        const localDirectory = createMemo(() => {
          const route = ctx.ui.router.current()
          if (route.type === "session" && route.sessionID !== props.sessionID) return
          if (route.type !== "session" && props.sessionID) return
          if (!location().workspaceID) return directory()
        })
        createEffect(() => {
          const dir = localDirectory()
          let active = true
          setGit(undefined)
          const refresh = async () => {
            setClock(new Date().toTimeString().slice(0, 5))
            if (!dir) return
            const status = await gitStatus(dir)
            if (active) setGit(status)
          }
          refresh()
          const timer = setInterval(refresh, 10_000)
          onCleanup(() => {
            active = false
            clearInterval(timer)
          })
        })
        const model = createMemo(() => {
          const current = ctx.ui.model.current()
          const id = current?.modelID ?? session()?.model?.id
          const provider = current?.providerID ?? session()?.model?.providerID
          const info = ctx.data.location.model.list(location())?.find(m => m.providerID === provider && m.id === id)
          return { name: info?.name ?? id, effort: current ? current.variant : session()?.model?.variant, limit: info?.limit.context }
        })
        const context = createMemo(() => props.sessionID
          ? usage(ctx.data.session.message.list(props.sessionID), session()?.revert?.messageID, model().limit)
          : undefined)
        const parts = createMemo(() => layout({
          clock: clock(), model: model().name, effort: model().effort,
          project: basename(directory() ?? ""), ...git(), context: context(),
        }, width()))
        const colors = () => ({
          base: ctx.theme.text.base, muted: ctx.theme.text.muted, accent: ctx.theme.hue.accent[500],
          ...(ctx.themeMode === "light"
            ? { good: "#008466", warning: "#ab6608", critical: "#b52562" }
            : { good: "#24a79c", warning: "#ce8116", critical: "#de4377" }),
        })
        return (
          <>
            {/* Reserve a second row without replacing the native prompt controls. */}
            <box width={0} height={2} />
            <box position="absolute" top={1} left={0} width="100%" height={1}
              onSizeChange={function () { const w = this.width; queueMicrotask(() => setWidth(w)) }}>
              <text wrapMode="none" truncate>
                <For each={parts()}>{part => <span style={{ fg: colors()[part.tone] }}>{part.text}</span>}</For>
              </text>
            </box>
          </>
        )
      },
    })
  },
})
