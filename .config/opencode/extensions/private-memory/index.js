import { mkdir, lstat } from "node:fs/promises"
import { homedir } from "node:os"
import { join } from "node:path"
import { createV2Setup } from "opencode-claude-memory"

export default {
  id: "opencode-private-memory",
  async setup(ctx) {
    if (ctx.options?.autoMemoryDirectory !== undefined) {
      throw new Error("OpenCode memory uses a private directory per project")
    }
    const root = join(homedir(), ".local/share/opencode/memory")
    await mkdir(root, { recursive: true, mode: 0o700 })
    const info = await lstat(root)
    if (!info.isDirectory() || (info.mode & 0o077)) {
      throw new Error(`Expected a private directory at ${root}`)
    }
    return createV2Setup({ CLAUDE_CONFIG_DIR: root })(ctx)
  },
}
