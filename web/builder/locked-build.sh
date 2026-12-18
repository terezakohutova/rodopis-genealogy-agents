#!/bin/sh
# Build under a lock so two sessions never build the same site at once (web/deploy.md).
# Usage: sh web/builder/locked-build.sh DATA_DIR OUT_DIR [LOCK_DIR]
# The lock defaults to DATA_DIR/_build.lock (for your site: genealogy/web/_build.lock), the same
# lock build.py --lock and web/deploy.md use.
# The lock is removed only by the process that created it, also on error, Ctrl+C or kill
# (not kill -9: then see "Stale lock" in web/deploy.md).
DATA="$1"; OUT="$2"; LOCK="${3:-$DATA/_build.lock}"
if [ -z "$DATA" ] || [ -z "$OUT" ]; then echo "usage: $0 DATA_DIR OUT_DIR [LOCK_DIR]"; exit 2; fi
if mkdir "$LOCK" 2>/dev/null; then
  trap 'rm -f "$LOCK/who.txt"; rmdir "$LOCK" 2>/dev/null' EXIT
  trap 'exit 130' INT
  trap 'exit 143' TERM
  echo "locked-build.sh pid $$ started $(date +%s) ($(date))" > "$LOCK/who.txt"
  python "$(dirname "$0")/build.py" "$DATA" "$OUT"
  exit $?
else
  echo "LOCK HELD: $LOCK exists ($(cat "$LOCK/who.txt" 2>/dev/null)). Wait and retry; delete nothing."
  exit 3
fi
