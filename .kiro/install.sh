#!/usr/bin/env bash
# Fetch the repos that ~/.kiro/skills links to. Safe to run again.
set -uo pipefail

say()  { printf '\033[1;35m[kiro]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[kiro] WARN:\033[0m %s\n' "$*"; }
has()  { command -v "$1" >/dev/null 2>&1; }
PATH="$HOME/.local/bin:$PATH"

if ! has kiro-cli; then
  say "Kiro CLI not found. Install it with: curl -fsSL https://cli.kiro.dev/install | bash"
  say "then run: bash ~/.kiro/install.sh"
  exit 0
fi

fetch() {
  local dest="$HOME/.claude/$1"
  [ -e "$dest" ] && return
  mkdir -p "$(dirname "$dest")"
  say "cloning $2"
  git clone --quiet --depth 1 "https://github.com/$2.git" "$dest" || warn "could not clone $2"
}

fetch plugins/marketplaces/ai-research-skills orchestra-research/AI-research-SKILLs
fetch plugins/marketplaces/anthropic-agent-skills anthropics/skills
fetch plugins/marketplaces/claude-plugins-official anthropics/claude-plugins-official
fetch plugins/marketplaces/cloudflare cloudflare/skills
fetch plugins/marketplaces/conorbronsdon-skills conorbronsdon/avoid-ai-writing
fetch plugins/marketplaces/phd-skills fcakyon/phd-skills
fetch plugins/marketplaces/skim dipta007/skim
fetch plugins/marketplaces/visual-explainer-marketplace dipta007/viz-ml
fetch skill-sources/Rebuttal-Done-Right a-little-hoof/Rebuttal-Done-Right
fetch skills/research-junshi junshi-research/research-junshi

for skill in "$HOME"/.kiro/skills/*; do
  [ -f "$skill/SKILL.md" ] || warn "broken skill: $(basename "$skill")"
done
for command in jq uvx npx zotero-mcp docling-mcp-server browse; do
  has "$command" || warn "$command not found; a hook or MCP server needs it"
done
say "ready. Sign in to exa-agent, huggingface and cloudflare from /mcp"
