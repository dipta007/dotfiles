#!/bin/bash
# tmux-resurrect post-save-layout hook. $1 = the new save file.
# A pane whose folder was deleted or remounted is saved with an empty path (":").
# Fill it from: its Claude session's folder > a Claude pane in the same window > the previous save > $HOME.

file="$1"
[ -f "$file" ] || exit 0
prev="$(dirname "$file")/last"
[ -f "$prev" ] || prev=/dev/null

claude_cwds="$(tmux list-panes -a -F '#{session_name}:#{window_index}.#{pane_index} #{pane_pid}' 2>/dev/null |
  while read -r pos pp; do
    for c in $pp $(pgrep -P "$pp"); do
      f="$HOME/.claude/sessions/$c.json"
      [ -f "$f" ] && { jq -r --arg p "$pos" '[$p, .cwd] | @tsv' "$f" 2>/dev/null; break; }
    done
  done)"

tmp="$file.fill"
awk -F'\t' -v H="$HOME" 'BEGIN{OFS="\t"}
  function ok(p,  q){ q=p; gsub(/\\ /," ",q); return q!="" && system("test -d \"" q "\"")==0 }
  FILENAME=="-" { p=$2; gsub(/ /,"\\ ",p); if(!ok(p)) next
                  c[$1]=p; split($1,a,"."); if(!(a[1] in w)) w[a[1]]=p; next }
  FILENAME!=ARGV[ARGC-1] { if($1=="pane" && $8!=":" && ok(substr($8,2))) old[$2":"$3"."$6]=substr($8,2); next }
  $1=="pane" && $8==":" { k=$2":"$3"."$6
    if(k in c) $8=":" c[k]; else if(($2":"$3) in w) $8=":" w[$2":"$3]
    else if(k in old) $8=":" old[k]; else $8=":" H }
  {print}' - "$prev" "$file" <<<"$claude_cwds" > "$tmp" 2>/dev/null && [ -s "$tmp" ] && mv "$tmp" "$file"
rm -f "$tmp"
exit 0
