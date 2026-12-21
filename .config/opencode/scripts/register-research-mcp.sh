#!/usr/bin/env bash
set -euo pipefail

for executable in opencode jq; do
  command -v "$executable" >/dev/null || { printf 'Missing executable: %s\n' "$executable" >&2; exit 1; }
done

config_dir="$(opencode debug paths config)"
existing="$(opencode debug config | jq -ce --arg dir "$config_dir" '
  [ .[] | select(.type == "document")
    | select(.path == ($dir + "/opencode.json") or .path == ($dir + "/opencode.jsonc"))
    | (.info.mcp.servers // {} | keys)[]
  ]')"

register() {
  local name="$1"
  shift
  if jq -e --arg name "$name" 'index($name) != null' <<<"$existing" >/dev/null; then
    printf 'Kept existing server: %s\n' "$name"
    return
  fi
  opencode mcp add "$name" --global "$@"
}

register_local() {
  local name="$1" executable="$2"
  shift 2
  if ! command -v "$executable" >/dev/null; then
    printf 'Skipped %s: %s is missing\n' "$name" "$executable"
    return
  fi
  register "$name" -- "$executable" "$@"
}

register_local semantic-scholar uvx --with 'mcp<2' semantic-scholar-mcp
register_local arxiv uvx arxiv-mcp-server
register_local zotero zotero-mcp serve
register_local pandoc uvx mcp-pandoc
register exa --url 'https://mcp.exa.ai/mcp?tools=web_search_exa,web_fetch_exa'
if command -v docling-mcp-server >/dev/null; then
  register docling --env DOCLING_MCP_CONVERSION_MODE=local -- docling-mcp-server --transport stdio conversion generation
else
  printf 'Skipped docling: docling-mcp-server is missing\n'
fi
