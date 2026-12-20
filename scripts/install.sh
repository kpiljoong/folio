#!/usr/bin/env bash
# Install Folio once and use it from both Claude Code and Codex.
#
# Clones (or updates) the repository into one place and links each skill
# into every agent's skills folder. Run it again to update.
#
#   ./scripts/install.sh              install or update
#   ./scripts/install.sh --uninstall  remove the links (the clone stays)
#
# Environment:
#   FOLIO_DIR      where the repository lives   (default ~/.local/share/folio)
#   FOLIO_TARGETS  skills folders to link into  (default "~/.claude/skills ~/.agents/skills")
set -euo pipefail

REPO_URL="https://github.com/kpiljoong/folio.git"
FOLIO_DIR="${FOLIO_DIR:-$HOME/.local/share/folio}"
TARGETS="${FOLIO_TARGETS:-$HOME/.claude/skills $HOME/.agents/skills}"

usage() {
  cat <<'USAGE'
Install Folio once and use it from both Claude Code and Codex.

  install.sh              install or update
  install.sh --uninstall  remove the links (the clone stays)

Environment:
  FOLIO_DIR      where the repository lives   (default ~/.local/share/folio)
  FOLIO_TARGETS  skills folders to link into  (default "~/.claude/skills ~/.agents/skills")
USAGE
}

uninstall() {
  for target in $TARGETS; do
    [ -d "$target" ] || continue
    for link in "$target"/*; do
      if [ -L "$link" ] && [[ "$(readlink "$link")" == "$FOLIO_DIR/skills/"* ]]; then
        rm "$link"
        echo "removed  $link"
      fi
    done
  done
  echo "Links removed. The clone in $FOLIO_DIR was kept; delete it yourself if you like."
}

install() {
  if [ -d "$FOLIO_DIR/.git" ]; then
    echo "updating $FOLIO_DIR"
    git -C "$FOLIO_DIR" fetch --quiet origin
    # Python caches are not edits: drop any that an older version had committed.
    git -C "$FOLIO_DIR" status --porcelain --untracked-files=no | sed 's/^...//' \
      | { grep -E '(__pycache__/|\.pyc$)' || true; } | while read -r f; do git -C "$FOLIO_DIR" checkout -- "$f" 2>/dev/null || true; done
    if ! git -C "$FOLIO_DIR" merge --ff-only --quiet "origin/main" 2>/dev/null; then
      # The history on GitHub was rewritten. Follow it, unless there are local edits.
      if [ -n "$(git -C "$FOLIO_DIR" status --porcelain --untracked-files=no | { grep -vE '(__pycache__/|\.pyc$)' || true; })" ]; then
        echo "error: $FOLIO_DIR has local changes and cannot be updated." >&2
        echo "       Keep them elsewhere, then run: git -C \"$FOLIO_DIR\" reset --hard origin/main" >&2
        exit 1
      fi
      backup="backup-$(date +%Y%m%d-%H%M%S)"
      git -C "$FOLIO_DIR" branch --quiet "$backup"
      echo "history changed upstream; resetting to origin/main (previous state kept as branch $backup)"
      git -C "$FOLIO_DIR" reset --quiet --hard "origin/main"
    fi
  else
    echo "cloning into $FOLIO_DIR"
    mkdir -p "$(dirname "$FOLIO_DIR")"
    git clone --quiet "$REPO_URL" "$FOLIO_DIR"
  fi

  skipped=0
  for target in $TARGETS; do
    mkdir -p "$target"
    # Remove links to skills that no longer exist (renamed or removed upstream).
    for link in "$target"/*; do
      if [ -L "$link" ] && [ ! -e "$link" ] && [[ "$(readlink "$link")" == "$FOLIO_DIR/skills/"* ]]; then
        rm "$link"
        echo "removed  $link (no longer in Folio)"
      fi
    done
    for skill in "$FOLIO_DIR"/skills/*/; do
      skill="${skill%/}"
      name="$(basename "$skill")"
      link="$target/$name"
      if [ -L "$link" ]; then
        ln -sfn "$skill" "$link"
        echo "linked   $link"
      elif [ -e "$link" ]; then
        echo "skipped  $link (a real folder with this name exists; move it and run again)"
        skipped=1
      else
        ln -s "$skill" "$link"
        echo "linked   $link"
      fi
    done
  done

  echo
  echo "Folio is installed for: $TARGETS"
  echo "Update later by running this script again."
  echo "If you also installed the Claude Code plugin, remove it to avoid duplicate skills."
  for target in $TARGETS; do
    for need in style structure page deck doc-review figure; do
      if [ ! -e "$target/$need" ]; then
        echo
        echo "note: Folio uses the Brief and figure skills, and '$need' is not in $target. Install them:"
        echo "  curl -fsSL https://raw.githubusercontent.com/kpiljoong/brief/main/scripts/install.sh | bash"
        echo "  curl -fsSL https://raw.githubusercontent.com/kpiljoong/figure/main/scripts/install.sh | bash"
        return "$skipped"
      fi
    done
  done
  return "$skipped"
}

case "${1:-}" in
  --uninstall) uninstall ;;
  ""|--install) install ;;
  -h|--help) usage ;;
  *) echo "unknown option: $1 (try --help)" >&2; exit 2 ;;
esac
