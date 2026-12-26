#!/usr/bin/env bash
# Install Upgrade Your Prompt: clone/update the repo, install `uyp`, copy skills.
set -euo pipefail

REPO_URL="${UYP_REPO:-https://github.com/richardpickett/upgrade-your-prompt.git}"
BRANCH="${UYP_BRANCH:-main}"
REF="${UYP_REF:-}"
DEST="${UYP_HOME:-$HOME/.upgrade-your-prompt}"
SKILL_SRC=""

usage() {
  printf '%s\n' "Usage: install.sh [--ref <tag-or-sha>] [--branch <name>]"
  printf '%s\n' "  Env: UYP_REF, UYP_BRANCH, UYP_HOME, UYP_REPO"
}

say() {
  printf '%s\n' "$*"
}

die() {
  printf 'uyp-install: %s\n' "$*" >&2
  exit 1
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --ref)
      REF="${2:-}"
      [[ -n "$REF" ]] || die "--ref requires a value"
      shift 2
      ;;
    --branch)
      BRANCH="${2:-}"
      [[ -n "$BRANCH" ]] || die "--branch requires a value"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      die "unknown argument: $1 (try --help)"
      ;;
  esac
done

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

checkout_target() {
  local label="$1"
  git -C "$DEST" fetch origin "$label" 2>/dev/null || git -C "$DEST" fetch --tags origin 2>/dev/null || true
  git -C "$DEST" checkout "$label"
}

ensure_repo() {
  local local_root=""
  if local_root="$(here_from_script)"; then
    DEST="$local_root"
    say "Using existing checkout: $DEST"
    if [[ -n "$REF" ]]; then
      say "Checking out ref: $REF"
      checkout_target "$REF"
    else
      git -C "$DEST" checkout "$BRANCH" >/dev/null 2>&1 || true
      git -C "$DEST" pull --ff-only origin "$BRANCH" 2>/dev/null || true
    fi
    return 0
  fi
  if [[ -d "$DEST/.git" ]]; then
    if [[ -n "$REF" ]]; then
      say "Updating $DEST to ref $REF"
      checkout_target "$REF"
    else
      say "Updating $DEST to $BRANCH"
      git -C "$DEST" fetch origin "$BRANCH"
      git -C "$DEST" checkout "$BRANCH"
      git -C "$DEST" pull --ff-only origin "$BRANCH"
    fi
    return 0
  fi
  say "Cloning $REPO_URL into $DEST"
  git clone "$REPO_URL" "$DEST"
  if [[ -n "$REF" ]]; then
    say "Checking out ref: $REF"
    checkout_target "$REF"
  else
    git -C "$DEST" checkout "$BRANCH"
  fi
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

copy_one_skill() {
  local skill_name="$1"
  local src="$DEST/.agents/skills/$skill_name/SKILL.md"
  [[ -f "$src" ]] || die "missing skill $src"
  local dest_root
  for dest_root in "$HOME/.cursor/skills/$skill_name" "$HOME/.agents/skills/$skill_name"; do
    mkdir -p "$dest_root"
    cp "$src" "$dest_root/SKILL.md"
    say "Skill copied to $dest_root/SKILL.md"
  done
}

copy_skills() {
  copy_one_skill uyp
  copy_one_skill uyp-interview
}

command -v git >/dev/null || die "git is required"
command -v python3 >/dev/null || die "python3 is required"

ensure_repo
[[ -x "$DEST/bin/uyp" ]] || chmod +x "$DEST/bin/uyp"
install_wrapper
copy_skills

say ""
say "Upgrade Your Prompt is ready."
if [[ -n "$REF" ]]; then
  say "  ref:     $REF"
else
  say "  branch:  $BRANCH"
fi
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
say "Agents: run 'uyp init' with uyp-interview, then load uyp for rewrite suggestions."
say "  $HOME/.cursor/skills/uyp-interview/SKILL.md"
say "  $HOME/.cursor/skills/uyp/SKILL.md"
say "  $HOME/.agents/skills/uyp-interview/SKILL.md"
say "  $HOME/.agents/skills/uyp/SKILL.md"