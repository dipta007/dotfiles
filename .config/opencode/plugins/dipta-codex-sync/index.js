import { lstatSync, readdirSync, readFileSync, realpathSync, symlinkSync } from "node:fs"
import { homedir } from "node:os"
import { join } from "node:path"

const collections = ["cloudflare-marketplace", "huggingface-skills", "ideation", "phd-skills", "skim"]
const reviewed = new Set(["docx", "frontend-design", "pdf", "pptx", "xlsx"])
const excluded = new Set([
  "android-widget-builder", "iphone-widget-builder", "dhrubo-paper-style", "avoid-ai-writing",
  "commit", "poster-kit", "posterly", "test-it", "mantra", "research-junshi", "research-map",
])
const incompatible = /\bopencode\b|`(?:skill|question)` tool|`(?:execute|webfetch|websearch)`|search\(\s*\{\s*namespace|\.claude\/|tools\[['"]/i
const sensitive = /\/(?:Users|Volumes)\/|^\s*private:\s*true|BEGIN [\w ]*PRIVATE KEY|(?:hf_|sk-|ghp_)[\w-]{30,}|AKIA[A-Z0-9]{16}/m

function portable(directory) {
  return readdirSync(directory, { withFileTypes: true }).every(entry => {
    if (entry.name.startsWith(".") && entry.name !== ".env.example") return false
    if (/^(private|credentials|secrets?)(\.|$)|\.(key|pem)$/i.test(entry.name)) return false
    const path = join(directory, entry.name)
    if (entry.isDirectory()) return portable(path)
    if (!entry.isFile() || !/\.(md|txt|py|sh|js|tsx|html|xml|xsd|json|example)$/.test(entry.name)) return false
    const text = readFileSync(path, "utf8")
    return !incompatible.test(text) && !sensitive.test(text)
  })
}

function sync() {
  const source = join(homedir(), ".config/opencode/skills")
  const target = join(homedir(), ".codex/skills")
  if (realpathSync(source) !== source || realpathSync(target) !== target) return
  const taken = new Set(readdirSync(target))
  for (const group of ["", ...collections]) {
    const base = join(source, group)
    if (!lstatSync(base, { throwIfNoEntry: false })?.isDirectory()) continue
    for (const entry of readdirSync(base, { withFileTypes: true })) {
      const name = entry.name
      if (!entry.isDirectory() || taken.has(name) || excluded.has(name)) continue
      if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(name) || /(^|-)(private|secrets?|personal)(-|$)/.test(name)) continue
      const directory = join(base, name)
      const file = join(directory, "SKILL.md")
      try {
        if (!lstatSync(file, { throwIfNoEntry: false })?.isFile()) continue
        const header = readFileSync(file, "utf8").match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)?.[1]
        if (header?.match(/^name: +(\S+)\s*$/m)?.[1] !== name || !/^description: +\S/m.test(header)) continue
        if (!group && !reviewed.has(name) && !/^(?:license: (?:MIT|Apache-2\.0)|compatibility: Codex)\s*$/m.test(header)) continue
        if (!portable(directory)) continue
        symlinkSync(directory, join(target, name))
      } catch (error) {
        if (error.code !== "EEXIST") console.warn("dipta.codex-sync", name, error.code)
      }
    }
  }
}

export default {
  id: "dipta.codex-sync",
  setup() {
    try {
      sync()
    } catch (error) {
      if (error.code !== "ENOENT") console.warn("dipta.codex-sync", error.code)
    }
  },
}
