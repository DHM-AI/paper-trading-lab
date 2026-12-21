#!/usr/bin/env bash
# Restore or publish paper state on the orphan `data` branch.
# Usage: sync_data_branch.sh restore
#        sync_data_branch.sh commit corki|memecoin|trend|carry|predmarket|stocks|options|all
set -euo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
MODE="${1:-}"
BOT="${2:-all}"
REMOTE="${DATA_REMOTE:-origin}"
WT="${DATA_WORKTREE:-/tmp/paper-data-wt}"

export GIT_TERMINAL_PROMPT=0
export GIT_AUTHOR_NAME="${GIT_AUTHOR_NAME:-github-actions[bot]}"
export GIT_AUTHOR_EMAIL="${GIT_AUTHOR_EMAIL:-41898282+github-actions[bot]@users.noreply.github.com}"
export GIT_COMMITTER_NAME="${GIT_COMMITTER_NAME:-$GIT_AUTHOR_NAME}"
export GIT_COMMITTER_EMAIL="${GIT_COMMITTER_EMAIL:-$GIT_AUTHOR_EMAIL}"

if [ "$(git rev-parse --abbrev-ref HEAD)" = "data" ]; then
  echo "refusing to sync while the data branch is checked out here" >&2
  exit 1
fi

exec 9>/tmp/paper-data-sync.lock
flock 9

copy_file() {
  local src="$1" dest="$2"
  if [ -f "$src" ]; then
    mkdir -p "$(dirname "$dest")"
    cp -f "$src" "$dest"
  fi
}

backup_sqlite() {
  python3 - "$1" "$2" <<'PY'
import os, sqlite3, sys
src, dest = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(dest), exist_ok=True)
tmp = dest + ".tmp"
if os.path.exists(tmp):
    os.remove(tmp)
src_conn = sqlite3.connect(src, timeout=60)
dst_conn = sqlite3.connect(tmp)
try:
    src_conn.backup(dst_conn)
    dst_conn.commit()
finally:
    dst_conn.close()
    src_conn.close()
os.replace(tmp, dest)
PY
}

remote_ref() {
  git rev-parse --verify --quiet "refs/remotes/${REMOTE}/data" >/dev/null
}

create_empty() {
  local empty commit
  empty=$(git mktree </dev/null)
  commit=$(git commit-tree "$empty" -m "Initialize paper data branch")
  if ! git worktree list --porcelain | grep -q "branch refs/heads/data"; then
    git update-ref refs/heads/data "$commit"
  fi
  git push "$REMOTE" refs/heads/data:refs/heads/data || true
  git fetch "$REMOTE" data
}

prepare_worktree() {
  local create="${1:-}"
  git fetch "$REMOTE" data || true
  if ! remote_ref; then
    if [ "$create" != "create" ]; then
      return 1
    fi
    create_empty
    if ! remote_ref; then
      echo "data branch is not on ${REMOTE}" >&2
      return 1
    fi
  fi
  if [ -f "$WT/.git" ] || [ -d "$WT/.git" ]; then
    git -C "$WT" checkout -B data "refs/remotes/${REMOTE}/data"
    git -C "$WT" reset --hard "refs/remotes/${REMOTE}/data"
    git -C "$WT" clean -fd
  else
    rm -rf "$WT"
    git worktree prune
    git worktree add --force "$WT" "refs/remotes/${REMOTE}/data"
    git -C "$WT" checkout -B data "refs/remotes/${REMOTE}/data"
  fi
}

overlay() {
  local bot="$1"
  mkdir -p "$WT/data/corki" "$WT/data/memecoin" "$WT/data/trend" "$WT/data/carry" "$WT/data/predmarket" \
    "$WT/data/stocks" "$WT/data/options"
  if [ "$bot" = "corki" ] || [ "$bot" = "all" ]; then
    if [ -f "$ROOT/bots/corki/data/paper.db" ]; then
      backup_sqlite "$ROOT/bots/corki/data/paper.db" "$WT/data/corki/paper.db"
      # GitHub rejects the push once this file passes 100MB. Trim the copy only.
      # cap_data_files.py later enforces a strict <50MB cap on every published file.
      python3 "$ROOT/scripts/shrink_corki_db.py" "$WT/data/corki/paper.db"
    fi
    copy_file "$ROOT/bots/corki/data/bot.log" "$WT/data/corki/bot.log"
    copy_file "$ROOT/bots/corki/data/checkpoint.json" "$WT/data/corki/checkpoint.json"
  fi
  if [ "$bot" = "memecoin" ] || [ "$bot" = "all" ]; then
    copy_file "$ROOT/bots/memecoin_graduation/data/live_paper_log.jsonl" "$WT/data/memecoin/live_paper_log.jsonl"
    copy_file "$ROOT/bots/memecoin_graduation/data/seen.json" "$WT/data/memecoin/seen.json"
    copy_file "$ROOT/bots/memecoin_graduation/data/bot.log" "$WT/data/memecoin/bot.log"
  fi
  if [ "$bot" = "trend" ] || [ "$bot" = "all" ]; then
    copy_file "$ROOT/bots/trend/data/backtest.json" "$WT/data/trend/backtest.json"
    copy_file "$ROOT/bots/trend/data/state.json" "$WT/data/trend/state.json"
    copy_file "$ROOT/bots/trend/data/equity.jsonl" "$WT/data/trend/equity.jsonl"
    copy_file "$ROOT/bots/trend/data/bot.log" "$WT/data/trend/bot.log"
  fi
  if [ "$bot" = "carry" ] || [ "$bot" = "all" ]; then
    copy_file "$ROOT/bots/carry/data/funding.json" "$WT/data/carry/funding.json"
    copy_file "$ROOT/bots/carry/data/result.json" "$WT/data/carry/result.json"
    copy_file "$ROOT/bots/carry/data/bot.log" "$WT/data/carry/bot.log"
  fi
  if [ "$bot" = "predmarket" ] || [ "$bot" = "all" ]; then
    copy_file "$ROOT/bots/predmarket/data/snapshots.jsonl" "$WT/data/predmarket/snapshots.jsonl"
    copy_file "$ROOT/bots/predmarket/data/resolutions.jsonl" "$WT/data/predmarket/resolutions.jsonl"
    copy_file "$ROOT/bots/predmarket/data/rules.json" "$WT/data/predmarket/rules.json"
    copy_file "$ROOT/bots/predmarket/data/state.json" "$WT/data/predmarket/state.json"
    copy_file "$ROOT/bots/predmarket/data/bot.log" "$WT/data/predmarket/bot.log"
  fi
  if [ "$bot" = "stocks" ] || [ "$bot" = "all" ]; then
    copy_file "$ROOT/bots/stocks/data/stocks_state.json" "$WT/data/stocks/stocks_state.json"
    copy_file "$ROOT/bots/stocks/data/stocks_log.jsonl" "$WT/data/stocks/stocks_log.jsonl"
    copy_file "$ROOT/bots/stocks/data/stocks_equity.csv" "$WT/data/stocks/stocks_equity.csv"
    copy_file "$ROOT/bots/stocks/data/bot.log" "$WT/data/stocks/bot.log"
  fi
  if [ "$bot" = "options" ] || [ "$bot" = "all" ]; then
    copy_file "$ROOT/bots/options/data/options_state.json" "$WT/data/options/options_state.json"
    copy_file "$ROOT/bots/options/data/options_log.jsonl" "$WT/data/options/options_log.jsonl"
    copy_file "$ROOT/bots/options/data/options_equity.csv" "$WT/data/options/options_equity.csv"
    copy_file "$ROOT/bots/options/data/bot.log" "$WT/data/options/bot.log"
  fi
}

write_summary() {
  local bot="$1"
  PAPER_BOT="$bot" python3 "$ROOT/scripts/write_summary.py" \
    --corki-db "$WT/data/corki/paper.db" \
    --corki-config "$ROOT/bots/corki/config.json" \
    --memecoin-log "$WT/data/memecoin/live_paper_log.jsonl" \
    --memecoin-seen "$WT/data/memecoin/seen.json" \
    --trend-backtest "$WT/data/trend/backtest.json" \
    --trend-state "$WT/data/trend/state.json" \
    --carry-result "$WT/data/carry/result.json" \
    --pred-rules "$WT/data/predmarket/rules.json" \
    --pred-state "$WT/data/predmarket/state.json" \
    --stocks-state "$WT/data/stocks/stocks_state.json" \
    --options-state "$WT/data/options/options_state.json" \
    --out-dir "$WT/data" \
    --bot "$bot"
}

cmd_restore() {
  mkdir -p "$ROOT/bots/corki/data" "$ROOT/bots/memecoin_graduation/data" \
    "$ROOT/bots/trend/data" "$ROOT/bots/carry/data" "$ROOT/bots/predmarket/data" \
    "$ROOT/bots/stocks/data" "$ROOT/bots/options/data"
  if ! prepare_worktree; then
    echo "no data branch yet; starting from empty paper state"
    return 0
  fi
  copy_file "$WT/data/corki/paper.db" "$ROOT/bots/corki/data/paper.db"
  copy_file "$WT/data/corki/bot.log" "$ROOT/bots/corki/data/bot.log"
  copy_file "$WT/data/memecoin/live_paper_log.jsonl" "$ROOT/bots/memecoin_graduation/data/live_paper_log.jsonl"
  copy_file "$WT/data/memecoin/seen.json" "$ROOT/bots/memecoin_graduation/data/seen.json"
  copy_file "$WT/data/memecoin/bot.log" "$ROOT/bots/memecoin_graduation/data/bot.log"
  copy_file "$WT/data/trend/backtest.json" "$ROOT/bots/trend/data/backtest.json"
  copy_file "$WT/data/trend/state.json" "$ROOT/bots/trend/data/state.json"
  copy_file "$WT/data/trend/equity.jsonl" "$ROOT/bots/trend/data/equity.jsonl"
  copy_file "$WT/data/trend/bot.log" "$ROOT/bots/trend/data/bot.log"
  copy_file "$WT/data/carry/funding.json" "$ROOT/bots/carry/data/funding.json"
  copy_file "$WT/data/carry/result.json" "$ROOT/bots/carry/data/result.json"
  copy_file "$WT/data/carry/bot.log" "$ROOT/bots/carry/data/bot.log"
  copy_file "$WT/data/predmarket/snapshots.jsonl" "$ROOT/bots/predmarket/data/snapshots.jsonl"
  copy_file "$WT/data/predmarket/resolutions.jsonl" "$ROOT/bots/predmarket/data/resolutions.jsonl"
  copy_file "$WT/data/predmarket/rules.json" "$ROOT/bots/predmarket/data/rules.json"
  copy_file "$WT/data/predmarket/state.json" "$ROOT/bots/predmarket/data/state.json"
  copy_file "$WT/data/predmarket/bot.log" "$ROOT/bots/predmarket/data/bot.log"
  copy_file "$WT/data/stocks/stocks_state.json" "$ROOT/bots/stocks/data/stocks_state.json"
  copy_file "$WT/data/stocks/stocks_log.jsonl" "$ROOT/bots/stocks/data/stocks_log.jsonl"
  copy_file "$WT/data/stocks/stocks_equity.csv" "$ROOT/bots/stocks/data/stocks_equity.csv"
  copy_file "$WT/data/stocks/bot.log" "$ROOT/bots/stocks/data/bot.log"
  copy_file "$WT/data/options/options_state.json" "$ROOT/bots/options/data/options_state.json"
  copy_file "$WT/data/options/options_log.jsonl" "$ROOT/bots/options/data/options_log.jsonl"
  copy_file "$WT/data/options/options_equity.csv" "$ROOT/bots/options/data/options_equity.csv"
  copy_file "$WT/data/options/bot.log" "$ROOT/bots/options/data/bot.log"
  echo "restored paper state from ${REMOTE}/data"
}

cmd_commit() {
  local bot="$1" attempt msg
  case "$bot" in
    corki|memecoin|trend|carry|predmarket|stocks|options|all) ;;
    *) echo "bot must be corki, memecoin, trend, carry, predmarket, stocks, options, or all" >&2; return 2 ;;
  esac
  if [ -n "${GITHUB_ACTIONS:-}" ]; then
    sleep $((RANDOM % 10))
  fi
  for attempt in 1 2 3 4 5; do
    prepare_worktree create
    overlay "$bot"
    write_summary "$bot"
    python3 "$ROOT/scripts/cap_data_files.py" cap-and-guard "$WT/data"
    git -C "$WT" add -A
    python3 "$ROOT/scripts/cap_data_files.py" guard "$WT/data"
    if git -C "$WT" diff --cached --quiet; then
      echo "no state changes"
      return 0
    fi
    msg="paper checkpoint ${bot} $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    if [ -n "${GITHUB_RUN_ID:-}" ]; then
      msg="${msg} run ${GITHUB_RUN_ID}"
    fi
    git -C "$WT" commit -m "$msg" --no-gpg-sign
    if git -C "$WT" push "$REMOTE" HEAD:data; then
      echo "pushed ${REMOTE} data (${bot})"
      return 0
    fi
    echo "push failed, attempt ${attempt}" >&2
    sleep $((attempt * 3))
  done
  echo "could not push the data branch" >&2
  return 1
}

case "$MODE" in
  restore) cmd_restore ;;
  commit) cmd_commit "$BOT" ;;
  *) echo "Usage: $0 restore|commit [corki|memecoin|trend|carry|predmarket|stocks|options|all]" >&2; exit 2 ;;
esac
