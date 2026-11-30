#!/usr/bin/env bash
# coopustone installer: copies the skills (and thin adapters) into a project for the agent tools it finds.
#
#   curl -fsSL https://raw.githubusercontent.com/needleapdo0610/coopustone/main/install.sh | bash
#   curl -fsSL .../install.sh | bash -s -- --tool claude,cursor
#   bash install.sh --update | --uninstall | --list | --dry-run
#
# Options:
#   --tool LIST     comma list: claude,cursor,codex,copilot,gemini,windsurf,cline,roo,zed,kiro,continue,generic (or "all")
#                   (default: auto-detect from the project; nothing detected -> claude,codex)
#   --dir PATH      project to install into (default: current directory)
#   --source PATH   use a local coopustone checkout instead of downloading
#   --ref REF       git branch or tag to download (default: main)
#   --update        re-download and re-sync; reuses the tools from the last install unless --tool is given
#   --uninstall     remove everything coopustone installed and restore any backups
#   --list          show detected tools and the plan, change nothing
#   --dry-run       same as --list
# Safety: files coopustone did not create are never overwritten; they are moved to
# <path>.coopustone-backup-<timestamp> first and restored on --uninstall.
# Needs: bash, cp, mv, mkdir, tar + curl (only when downloading). No Node, no Python.
set -euo pipefail

REPO="needleapdo0610/coopustone"
REF="main"; DIR="$PWD"; SOURCE=""; TOOLS=""; MODE="install"
while [ $# -gt 0 ]; do
  case "$1" in
    --tool|--tools) TOOLS="$2"; shift 2 ;;
    --tool=*|--tools=*) TOOLS="${1#*=}"; shift ;;
    --dir) DIR="$2"; shift 2 ;;
    --source) SOURCE="$2"; shift 2 ;;
    --ref) REF="$2"; shift 2 ;;
    --update) MODE="update"; shift ;;
    --uninstall) MODE="uninstall"; shift ;;
    --list|--dry-run) MODE="list"; shift ;;
    -h|--help) sed -n '2,22p' "${BASH_SOURCE[0]:-/dev/null}" 2>/dev/null || echo "see https://github.com/$REPO"; exit 0 ;;
    *) echo "coopustone: unknown option $1" >&2; exit 2 ;;
  esac
done

[ -d "$DIR" ] || { echo "coopustone: --dir $DIR does not exist" >&2; exit 2; }
DIR="$(cd "$DIR" && pwd)"
STATE="$DIR/.coopustone"
MANIFEST="$STATE/manifest.tsv"
TS="$(date +%Y%m%d%H%M%S)"
say() { printf 'coopustone: %s\n' "$*"; }

# ---------- uninstall ----------
remove_block() {  # remove the marked block (and trailing blank lines) from a file; portable awk only
  local f="$1" tmp
  [ -f "$f" ] || return 0
  tmp="$(mktemp)"
  awk '/<!-- coopustone:start -->/{skip=1; next} /<!-- coopustone:end -->/{skip=0; next} skip{next}
       /^[[:space:]]*$/{blank=blank $0 "\n"; next} {printf "%s", blank; blank=""; print}' "$f" > "$tmp"
  cat "$tmp" > "$f"; rm -f "$tmp"
}

prune_created() {  # rmdir (deepest first) directories coopustone created, only if empty
  printf '%s\n' "$1" | awk -F'\t' '$1=="mkdir"{print length($2) "\t" $2}' | sort -rn | cut -f2 |
    while IFS= read -r p; do [ -n "$p" ] && rmdir "$DIR/$p" 2>/dev/null || true; done
}

uninstall() {
  [ -f "$MANIFEST" ] || { say "nothing to uninstall in $DIR"; return 0; }
  while IFS=$'\t' read -r kind path backup created; do
    [ -n "$kind" ] || continue
    case "$kind" in
      mkdir) ;;
      dir|file)
        rm -rf "${DIR:?}/$path"
        if [ "$backup" != "-" ] && [ -e "$DIR/$backup" ]; then mv "$DIR/$backup" "$DIR/$path"; say "restored $path from backup"; fi ;;
      block)
        remove_block "$DIR/$path"
        if [ "$created" = "1" ] && [ ! -s "$DIR/$path" ]; then rm -f "$DIR/$path"; fi
        if [ "$backup" != "-" ]; then rm -f "$DIR/$backup"; fi ;;
    esac
  done < "$MANIFEST"
  prune_created "$(cat "$MANIFEST")" all
  rm -rf "$STATE"
  say "uninstalled from $DIR"
}

if [ "$MODE" = "uninstall" ]; then uninstall; exit 0; fi

# ---------- source ----------
CLEANUP=""
trap '[ -n "$CLEANUP" ] && rm -rf "$CLEANUP"' EXIT
script_dir=""
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; fi
if [ -z "$SOURCE" ] && [ "$MODE" != "update" ] && [ -n "$script_dir" ] && [ -f "$script_dir/skills/coopustone/SKILL.md" ]; then
  SOURCE="$script_dir"
fi
if [ -z "$SOURCE" ]; then
  command -v curl >/dev/null || { echo "coopustone: curl is required to download (or pass --source)" >&2; exit 1; }
  CLEANUP="$(mktemp -d)"
  say "downloading $REPO@$REF"
  curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$REF" | tar -xz -C "$CLEANUP"
  SOURCE="$(find "$CLEANUP" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
fi
SOURCE="$(cd "$SOURCE" && pwd)"
TARGETS="$SOURCE/adapters/targets.tsv"
[ -f "$TARGETS" ] || { echo "coopustone: $TARGETS missing (bad source)" >&2; exit 1; }
VERSION="$(awk -F'\t' '$1=="# version"{print $2}' "$TARGETS")"
SKILLS="$(awk -F'\t' '$1=="# skills"{print $2}' "$TARGETS" | tr ',' ' ')"
DEFAULT="$(awk -F'\t' '$1=="# default"{print $2}' "$TARGETS")"

# ---------- tools ----------
detect() {
  local found="" line tool markers m
  line="$(awk -F'\t' '$1=="# detect"' "$TARGETS")"
  for pair in $(printf '%s' "$line" | cut -f2- | tr '\t' ' '); do
    tool="${pair%%=*}"; markers="${pair#*=}"
    [ "$markers" = "-" ] && continue
    for m in $(printf '%s' "$markers" | tr ',' ' '); do
      if [ -e "$DIR/$m" ]; then found="$found,$tool"; break; fi
    done
  done
  printf '%s' "${found#,}"
}
if [ -z "$TOOLS" ] && [ "$MODE" = "update" ] && [ -f "$STATE/tools" ]; then TOOLS="$(cat "$STATE/tools")"; fi
if [ -z "$TOOLS" ]; then
  TOOLS="$(detect)"
  if [ -z "$TOOLS" ]; then TOOLS="$DEFAULT"; say "no agent tool detected; using default: $TOOLS"; else say "detected: $TOOLS"; fi
fi
KNOWN=" $(awk -F'\t' '!/^#/{print $1}' "$TARGETS" | sort -u | tr '\n' ' ')"
TOOLS="$(printf '%s' "$TOOLS" | tr -d ' ')"
if [ "$TOOLS" = "all" ]; then TOOLS="$(printf '%s' "$KNOWN" | sed 's/^ *//; s/ *$//' | tr ' ' ',')"; fi
for t in $(printf '%s' "$TOOLS" | tr ',' ' '); do
  case "$KNOWN" in *" $t "*) ;; *) echo "coopustone: unknown tool '$t' (known:$KNOWN)" >&2; exit 2 ;; esac
done

# ---------- plan ----------
PLAN=""   # lines: kind|dest|src
planned_dest() { printf '%s\n' "$PLAN" | awk -F'|' -v d="$1" '$2==d{f=1} END{exit !f}'; }
# claude first so tools that also read .claude/skills can reuse it
# A plain loop: macOS /bin/bash 3.2 cannot parse `case` inside `$(...)`.
ORDERED=""
for t in claude cursor codex copilot gemini windsurf cline roo zed kiro continue generic; do
  case ",$TOOLS," in *",$t,"*) ORDERED="$ORDERED$t " ;; esac
done
for t in $ORDERED; do
  while IFS=$'\t' read -r tool kind dest alts src; do
    [ "$tool" = "$t" ] || continue
    if planned_dest "$dest"; then continue; fi
    skip=0
    if [ "$kind" = "skills" ] && [ "$alts" != "-" ]; then
      for a in $(printf '%s' "$alts" | tr ',' ' '); do planned_dest "$a" && skip=1; done
    fi
    [ $skip = 1 ] && continue
    PLAN="$PLAN$kind|$dest|$src
"
  done < <(grep -v '^#' "$TARGETS")
done

if [ "$MODE" = "list" ]; then
  say "version $VERSION, tools: $TOOLS"
  printf '%s' "$PLAN" | while IFS='|' read -r kind dest src; do [ -n "$kind" ] && echo "  $kind -> $dest"; done
  exit 0
fi

# ---------- install ----------
OLD=""; [ -f "$MANIFEST" ] && OLD="$(cat "$MANIFEST")"
ours() { printf '%s\n' "$OLD" | awk -F'\t' -v p="$1" '$2==p{f=1} END{exit !f}'; }
old_backup() { printf '%s\n' "$OLD" | awk -F'\t' -v p="$1" '$2==p{print $3; exit}'; }
NEW=""
record() { NEW="$NEW$1	$2	$3	$4
"; }

ensure_parent() {  # mkdir -p the parent of a relpath, recording every directory we create
  local rel="$1" parent missing="" p
  parent="$(dirname "$rel")"
  p="$parent"
  while [ "$p" != "." ] && [ ! -d "$DIR/$p" ]; do missing="$p $missing"; p="$(dirname "$p")"; done
  mkdir -p "$DIR/$parent"
  for p in $missing; do
    printf '%s\n' "$OLD$NEW" | awk -F'\t' -v q="$p" '$1=="mkdir" && $2==q{f=1} END{exit !f}' || record mkdir "$p" - 0
  done
}

place() {  # kind relpath srcpath
  local kind="$1" rel="$2" src="$3" dest="$DIR/$2" backup="-"
  if ours "$rel"; then
    backup="$(old_backup "$rel")"; rm -rf "$dest"
  elif [ -e "$dest" ] || [ -L "$dest" ]; then
    backup="$rel.coopustone-backup-$TS"; mv "$dest" "$DIR/$backup"; say "backed up existing $rel -> $backup"
  fi
  ensure_parent "$rel"
  cp -R "$src" "$dest"
  find "$dest" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
  record "$kind" "$rel" "$backup" 0
}

while IFS='|' read -r kind dest src; do
  [ -n "$kind" ] || continue
  case "$kind" in
    skills)
      for s in $SKILLS; do place dir "$dest/$s" "$SOURCE/skills/$s"; done ;;
    file)
      place file "$dest" "$SOURCE/adapters/$src" ;;
    block)
      f="$DIR/$dest"; created=0; backup="-"
      if ours "$dest"; then backup="$(old_backup "$dest")"; created="$(printf '%s\n' "$OLD" | awk -F'\t' -v p="$dest" '$2==p{print $4; exit}')"
      elif [ -f "$f" ]; then backup="$dest.coopustone-backup-$TS"; cp "$f" "$DIR/$backup"
      else created=1; fi
      remove_block "$f" 2>/dev/null || true
      { [ -s "$f" ] && printf '\n'; printf '<!-- coopustone:start -->\n'; cat "$SOURCE/adapters/$src"; printf '<!-- coopustone:end -->\n'; } >> "$f"
      record block "$dest" "$backup" "$created" ;;
  esac
done <<< "$PLAN"

# remove paths from a previous install that the new plan no longer covers
if [ -n "$OLD" ]; then
  while IFS=$'\t' read -r kind path backup created; do
    [ -n "$kind" ] || continue
    [ "$kind" = "mkdir" ] && continue
    printf '%s\n' "$NEW" | awk -F'\t' -v p="$path" '$2==p{f=1} END{exit !f}' && continue
    case "$kind" in
      dir|file) rm -rf "${DIR:?}/$path"; [ "$backup" != "-" ] && [ -e "$DIR/$backup" ] && mv "$DIR/$backup" "$DIR/$path" ;;
      block) remove_block "$DIR/$path"; [ "$created" = "1" ] && [ ! -s "$DIR/$path" ] && rm -f "$DIR/$path" ;;
    esac
    say "removed $path (no longer selected)"
  done <<< "$OLD"
fi

# keep created-dir records from earlier installs, then drop the ones that are now empty
if [ -n "$OLD" ]; then
  while IFS=$'\t' read -r kind path backup created; do
    [ "$kind" = "mkdir" ] || continue
    printf '%s\n' "$NEW" | awk -F'\t' -v q="$path" '$1=="mkdir" && $2==q{f=1} END{exit !f}' || record mkdir "$path" - 0
  done <<< "$OLD"
fi
prune_created "$NEW"

mkdir -p "$STATE"
printf '%s' "$NEW" | LC_ALL=C sort > "$MANIFEST"
printf '%s\n' "$TOOLS" > "$STATE/tools"
printf '%s\n' "$VERSION" > "$STATE/version"
say "installed v$VERSION for: $TOOLS"
printf '%s' "$PLAN" | while IFS='|' read -r kind dest src; do [ -n "$kind" ] && echo "  $kind -> $dest"; done
cat <<'TXT'
Next: open your agent and type
  coopustone <what you want to improve>     e.g. coopustone buttons are hard to tap on mobile
(Claude Code / Cursor / Copilot / Cline / Kiro / Zed / Windsurf: /coopustone <...>; Codex: $coopustone <...>; Gemini CLI: /coopustone <...>)
Undo with: bash install.sh --uninstall   (or the same curl | bash -s -- --uninstall)
TXT
