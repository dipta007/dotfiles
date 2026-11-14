# brew prefix differs per host: ~/.linuxbrew on corax, /home/linuxbrew on shared boxes.
for __brew in "$HOME/.linuxbrew/bin/brew" /home/linuxbrew/.linuxbrew/bin/brew /opt/homebrew/bin/brew; do
  [ -x "$__brew" ] && { eval "$("$__brew" shellenv)"; break; }
done
unset __brew
if [[ $- == *i* ]]; then
  # brew zsh missing on some boxes (scify). exec of a missing binary kills the
  # login shell -> ssh drops you. Probe first, fall back to system zsh.
  for _z in "${HOMEBREW_PREFIX:-$HOME/.linuxbrew}/bin/zsh" /usr/bin/zsh /bin/zsh; do
    if [[ -x $_z ]]; then
      export SHELL="$_z"
      exec "$_z" -l
    fi
  done
  unset _z   # no zsh anywhere: stay in bash, don't die
fi

export PATH=$HOME/.toolbox/bin:$PATH
