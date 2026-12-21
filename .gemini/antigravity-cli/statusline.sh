#!/bin/bash
# Antigravity CLI status line (1 line), matched to ~/.claude/hooks/statusline.sh.
# clock · model · effort · dir @ branch · context% left · quota buckets

input="$(cat)"

model="$(printf '%s' "$input" | jq -r '.model.display_name // "?"' 2>/dev/null)"
dir="$(printf '%s' "$input" | jq -r '.workspace.current_dir // .cwd // empty' 2>/dev/null)"
[ -z "$dir" ] && dir="$PWD"
proj="$(basename "$dir")"
remain="$(printf '%s' "$input" | jq -r '.context_window.remaining_percentage // empty' 2>/dev/null)"
cw_size="$(printf '%s' "$input" | jq -r '.context_window.context_window_size // empty' 2>/dev/null)"
cw_in="$(printf '%s' "$input" | jq -r '.context_window.total_input_tokens // 0' 2>/dev/null)"
effort="$(printf '%s' "$input" | jq -r '.model.effort // empty' 2>/dev/null)"

C_GREEN=$'\033[38;5;108m'
C_YELLOW=$'\033[38;5;179m'
C_RED=$'\033[38;5;174m'
C_GRAY=$'\033[38;5;245m'
C_WHITE=$'\033[38;5;252m'
C_CYAN=$'\033[38;5;109m'
C_RESET=$'\033[0m'
SEP=" ${C_GRAY}·${C_RESET} "

case "$(printf '%s' "$model" | tr '[:upper:]' '[:lower:]')" in
  *haiku*)  C_MODEL=$'\033[38;5;72m'  ;;
  *sonnet*) C_MODEL=$'\033[38;5;173m' ;;
  *opus*)   C_MODEL=$'\033[38;5;131m' ;;
  *)        C_MODEL="$C_CYAN"         ;;
esac

branch="$(git -C "$dir" rev-parse --abbrev-ref HEAD 2>/dev/null)"
git_part=""
if [ -n "$branch" ]; then
  dirty=""
  [ -n "$(git -C "$dir" status --porcelain 2>/dev/null)" ] && dirty=" ${C_YELLOW}●${C_RESET}"
  git_part=" ${C_GRAY}@${C_RESET} ${C_GREEN}${branch}${C_RESET}${dirty}"
fi

hnum() {
  local n="$1"
  if   [ "$n" -ge 1000000 ]; then awk "BEGIN{printf \"%.1fM\", $n/1000000}"
  elif [ "$n" -ge 1000 ];    then awk "BEGIN{printf \"%dk\", $n/1000}"
  else printf '%d' "$n"; fi
}

ctx_part=""
if [ -n "$remain" ]; then
  pct="$(printf '%.0f' "$remain")"
  if   [ "$pct" -le 15 ]; then cc="$C_RED";    bc=$'\033[38;5;095m'
  elif [ "$pct" -le 35 ]; then cc="$C_YELLOW"; bc=$'\033[38;5;101m'
  else                         cc="$C_GREEN";  bc=$'\033[38;5;065m'; fi
  ce=$'\033[38;5;238m'
  filled=$(( (pct * 7 + 50) / 100 ))
  [ "$filled" -gt 7 ] && filled=7
  [ "$filled" -lt 0 ] && filled=0
  bar=""; i=0
  while [ "$i" -lt 7 ]; do
    if [ "$i" -lt "$filled" ]; then bar="${bar}${bc}█"; else bar="${bar}${ce}░"; fi
    i=$((i+1))
  done
  ctx_part="🧠 ${bar}${C_RESET} ${cc}${pct}%${C_RESET}"
  if [ -n "$cw_size" ] && [ "$cw_size" -gt 0 ] 2>/dev/null; then
    rem_tok=$(( cw_size - cw_in )); [ "$rem_tok" -lt 0 ] && rem_tok=0
    ctx_part="${ctx_part} ${C_GRAY}$(hnum "$rem_tok")/$(hnum "$cw_size") left${C_RESET}"
  fi
fi

effort_part=""
if [ -n "$effort" ]; then
  case "$effort" in
    low)    ec="$C_GRAY"   ;;
    medium) ec="$C_GREEN"  ;;
    high)   ec="$C_YELLOW" ;;
    *)      ec="$C_MODEL"  ;;
  esac
  effort_part="${ec}${effort}${C_RESET}"
fi

rfmt() {
  local s="$1"
  [ "$s" -lt 0 ] && s=0
  local d=$(( s / 86400 )); s=$(( s % 86400 ))
  local h=$(( s / 3600 ));  s=$(( s % 3600 ))
  local m=$(( s / 60 ))
  if   [ "$d" -gt 0 ]; then printf '%dd%dh' "$d" "$h"
  elif [ "$h" -gt 0 ]; then printf '%dh%dm' "$h" "$m"
  else printf '%dm' "$m"; fi
}

rlfmt() {
  local used_pct="$1" emoji="$2" label="$3" ttr="$4" c
  local p="$(printf '%.0f' "$used_pct")"
  if   [ "$p" -ge 85 ]; then c="$C_RED"
  elif [ "$p" -ge 60 ]; then c="$C_YELLOW"
  else                       c="$C_GREEN"; fi
  local out
  out="$(printf '%s %s %s%s%%%s' "$emoji" "$label" "$c" "$p" "$C_RESET")"
  if [ -n "$ttr" ] && [ "$ttr" -gt 0 ] 2>/dev/null; then
    out="${out} ${C_GRAY}→ $(rfmt "$ttr")${C_RESET}"
  fi
  printf '%s' "$out"
}

quota_parts=()
while IFS=$'\t' read -r qkey qrem qttr; do
  [ -z "$qkey" ] && continue
  qused="$(awk "BEGIN{u=(1-${qrem})*100; if(u<0)u=0; if(u>100)u=100; printf \"%.0f\", u}")"
  lowkey="$(printf '%s' "$qkey" | tr '[:upper:]' '[:lower:]')"
  case "$lowkey" in
    *5h*|*hour*) qemoji="📊"; qlabel="5h" ;;
    *7d*|*week*) qemoji="📆"; qlabel="7d" ;;
    *)           qemoji="📊"; qlabel="$qkey" ;;
  esac
  quota_parts+=("$(rlfmt "$qused" "$qemoji" "$qlabel" "$qttr")")
done < <(printf '%s' "$input" | jq -r '
  (.quota // {}) | to_entries
  | map(select(.value.remaining_fraction != null))
  | sort_by(if (.key | ascii_downcase | test("5h|hour")) then 0 elif (.key | ascii_downcase | test("7d|week")) then 1 else 2 end, .key)
  | .[]
  | [.key, (.value.remaining_fraction | tostring), ((.value.reset_in_seconds // "") | tostring)]
  | @tsv
' 2>/dev/null)

clock_part="🕐 ${C_WHITE}$(date +%H:%M)${C_RESET}"
line="${clock_part}${SEP}${C_MODEL}🤖 ${model}${C_RESET}"
add() { [ -n "$1" ] && line="${line}${SEP}$1"; }
add "$effort_part"
line="${line}${SEP}📁 ${proj}${git_part}"
add "$ctx_part"
for qp in "${quota_parts[@]}"; do
  add "$qp"
done

printf '%s' "$line"
