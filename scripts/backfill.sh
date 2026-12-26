#!/bin/sh
# First full download, run on a machine with time to spare (about two days at 1 request/second/host).
# Fedlex and LexFind are different hosts, so they run side by side. Resumable: run it again after a stop.
#   sh scripts/backfill.sh            (from the repository root)
# Optional local mirrors of files fetched earlier: SWISSLAW_FEDLEX_SEED, SWISSLAW_LEXFIND_SEED.
set -u
cd "$(dirname "$0")/.."
mkdir -p .cache
git config gc.pruneExpire never      # blobs are unreachable until the next build: never prune them
git config gc.auto 0

python3 -m swisslaw sync --source fedlex --no-catalog --budget-minutes 100000 > .cache/backfill-fedlex.log 2>&1 &
FED=$!
(
  for ct in zh be lu ur sz ow nw gl zg fr so bs bl sh ar ai sg gr ag tg ti vd vs ne ge ju; do
    python3 -m swisslaw sync --source "cantons/$ct" --budget-minutes 100000 || echo "cantons/$ct failed"
  done
) > .cache/backfill-cantons.log 2>&1 &
CAN=$!

# every two hours: make the new blobs reachable and pack them
while kill -0 $FED 2>/dev/null || kill -0 $CAN 2>/dev/null; do
  sleep 7200
  python3 -m swisslaw build >> .cache/backfill-build.log 2>&1 && git gc -q --prune=never
done
python3 -m swisslaw build >> .cache/backfill-build.log 2>&1
python3 -m swisslaw coverage
git gc -q --prune=never
echo done
