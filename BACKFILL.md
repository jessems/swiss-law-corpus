# Backfill status (first full download)

**Paused 2026-12-27 ~04:30 UTC** (server power-down). Nothing is lost: progress is in the tables.

| Source | State |
|---|---|
| Federal (Fedlex) | 44,049 of 90,448 version files fetched; 46,399 `pending` |
| Cantons complete | ZH, BE, LU, UR, SZ, OW, NW (18 scans without text marked `absent`) |
| AI | 30 of 1,571 files (test run) |
| GL | catalog half read (act records cached locally in `.cache/lexfind/tol`), no versions yet |
| SG, GR, AG, TG, TI, VD, VS, NE, GE, JU, ZG, FR, SO, BS, BL, SH, AR | not started |

Live numbers: [COVERAGE.md](COVERAGE.md); per-file state: `data/versions/**.csv` (`state` column).
Pushed: `main` e2add311 (tables), `laws` bbea41bb (38,156 dated commits, interim build).

## Resume

On the machine with the local clone (its `.git` holds every fetched text; the `laws` branch on
GitHub has all of them too, so a fresh clone with `git fetch origin laws:laws` also works):

```sh
cd swiss-law-corpus
# optional: local mirrors of files fetched earlier, so they are not requested again
export SWISSLAW_FEDLEX_SEED=/root/.t3/projects/lean-law-research/repos/lean-swiss-law/.cache/xml
export SWISSLAW_LEXFIND_SEED=/root/.t3/projects/lean-law-research/repos/lean-swiss-law/.cache/lexfind
setsid nohup sh scripts/backfill.sh > .cache/backfill.log 2>&1 < /dev/null &
```

`scripts/backfill.sh` fetches only `pending`/`failed` rows: Fedlex (~13 h left) and the cantons in
sequence (~1.5 days left; finished cantons only do a quick check of LexFind's change feed).
Progress: `.cache/backfill-fedlex.log`, `.cache/backfill-cantons.log`. Stop cleanly with `kill -TERM`
on the `python3 -m swisslaw sync` processes (they save before exiting) and on `backfill.sh` first.
Run only one process per source: two processes for one source overwrite each other's table.

Alternative: let GitHub Actions finish it (`gh workflow enable "Sync laws"`); each daily run fetches
for about five hours and continues from the tables. Do not run it while a local backfill is running.

## After the download

1. `python3 -m swisslaw build && python3 -m swisslaw coverage && git gc --prune=never`
2. `git push --force origin laws`, then commit `data/` and `COVERAGE.md` and push `main`
3. `gh workflow enable "Sync laws" -R jessems/swiss-law-corpus` (daily schedule, `data/schedule.json`)
4. In lean-swiss-law: `git -C vendor/swiss-law-corpus pull origin main`, commit the new submodule pin
5. Delete this file.
