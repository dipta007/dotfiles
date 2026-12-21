import assert from "node:assert/strict"
import test from "node:test"
import { layout, usage } from "./status.mjs"

const last = {
  type: "assistant", id: "a",
  tokens: { input: 100000, output: 10000, reasoning: 2000, cache: { read: 160000, write: 8000 } },
}
const context = usage([last], undefined, 1000000)

test("remaining context includes cached, output and reasoning tokens", () => {
  assert.deepEqual(context, { percent: 72, counts: "720k/1M left", bar: "█████░░" })
  assert.equal(usage([last], undefined, 140000).percent, 0)
  assert.equal(usage([last], undefined, 0), undefined)
  assert.equal(usage([], undefined, 1000000), undefined)
})

test("usage respects compaction and the revert boundary", () => {
  const messages = [last, { id: "b", type: "compaction", status: "completed" }]
  assert.equal(usage(messages, undefined, 1000000), undefined)
  assert.deepEqual(usage(messages, "b", 1000000), context)
  assert.equal(usage(messages, "missing", 1000000), undefined)
})

test("a narrow prompt keeps the meaning of the percentage", () => {
  const data = { clock: "21:15", model: "GPT-6.1 Terra", effort: "high", project: "code_agent", branch: "main", dirty: true, context }
  const line = width => layout(data, width).map(part => part.text).join("")
  assert.equal(line(120), "🕐 21:15 · 🤖 GPT-6.1 Terra · high · 📁 code_agent @ main ● · 🧠 █████░░ 72% · 720k/1M left")
  assert.match(line(54), /@ main ● .*72% left$/)
  data.branch = "very-long-branch".repeat(20)
  for (let width = 12; width <= 120; width++) {
    const text = line(width)
    assert.match(text, /72%.*left$/)
    assert.ok([...text].reduce((sum, c) => sum + (c.codePointAt(0) > 65535 ? 2 : 1), 0) <= width)
  }
})
