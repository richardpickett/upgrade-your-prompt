#!/usr/bin/env bash
# Install Upgrade Your Prompt: clone/update the repo, install `uyp`, copy the skill.
set -euo pipefail

REPO_URL="${UYP_REPO:-https://github.com/richardpickett/upgrade-your-prompt.git}"
BRANCH="${UYP_BRANCH:-main}"
DEST="${UYP_HOME:-$HOME/.upgrade-your-prompt}"
SKILL_SRC=""

say() {
  printf '%s\n' "$*"
}

die() {
  printf 'uyp-install: %s\n' "$*" >&2
  exit 1
}

here_from_script() {
  local source="${BASH_SOURCE[0]:-}"
  if [[ -z "$source" || "$source" == /dev/fd/* || "$source" == /proc/self/fd/* ]]; then
    return 1
  fi
  local dir
  dir="$(cd "$(dirname "$source")" && pwd)"
  if [[ -x "$dir/bin/uyp" && -f "$dir/.agents/skills/uyp/SKILL.md" ]]; then
    printf '%s\n' "$dir"
    return 0
  fi
  return 1
}

ensure_repo() {
  local local_root=""
  if local_root="$(here_from_script)"; then
    DEST="$local_root"
    say "Using existing checkout: $DEST"
    git -C "$DEST" checkout "$BRANCH" >/dev/null 2>&1 || true
    return 0
  fi
  if [[ -d "$DEST/.git" ]]; then
    say "Updating $DEST to $BRANCH"
    git -C "$DEST" fetch origin "$BRANCH"
    git -C "$DEST" checkout "$BRANCH"
    git -C "$DEST" pull --ff-only origin "$BRANCH"
    return 0
  fi
  say "Cloning $REPO_URL ($BRANCH) into $DEST"
  git clone --branch "$BRANCH" --single-branch "$REPO_URL" "$DEST"
}

install_wrapper() {
  local bindir wrapper
  if [[ -w /usr/local/bin ]] || mkdir -p /usr/local/bin 2>/dev/null && [[ -w /usr/local/bin ]]; then
    bindir=/usr/local/bin
  else
    bindir="$HOME/bin"
    mkdir -p "$bindir"
  fi
  wrapper="$bindir/uyp"
  cat >"$wrapper" <<EOF
#!/usr/bin/env bash
export UYP_ROOT="$DEST"
exec "$DEST/bin/uyp" "\$@"
EOF
  chmod +x "$DEST/bin/uyp" "$wrapper"
  WRAPPER="$wrapper"
  BINDIR="$bindir"
}

copy_skill() {
  SKILL_SRC="$DEST/.agents/skills/uyp/SKILL.md"
  [[ -f "$SKILL_SRC" ]] || die "missing skill $SKILL_SRC"
  local copied=0
  local dest
  for dest in "$HOME/.cursor/skills/uyp" "$HOME/.agents/skills/uyp"; do
    mkdir -p "$dest"
    cp "$SKILL_SRC" "$dest/SKILL.md"
    say "Skill copied to $dest/SKILL.md"
    copied=1
  done
  [[ "$copied" -eq 1 ]] || die "could not copy skill"
}

command -v git >/dev/null || die "git is required"
command -v python3 >/dev/null || die "python3 is required"

ensure_repo
[[ -x "$DEST/bin/uyp" ]] || chmod +x "$DEST/bin/uyp"
install_wrapper
copy_skill

say ""
say "Upgrade Your Prompt is ready."
say "  command: $WRAPPER"
if [[ "$BINDIR" == "$HOME/bin" ]]; then
  say "  PATH:    add $BINDIR to PATH if 'uyp' is not found"
fi
say ""
say "Next:"
say "  uyp init"
say "  uyp --prompt \"your prompt\""
say "  uyp path/to/session.jsonl"
say ""
say "Agents: load the 'uyp' skill and point it at a session JSONL for rewrite suggestions."
say "  $HOME/.cursor/skills/uyp/SKILL.md"
say "  $HOME/.agents/skills/uyp/SKILL.md"
