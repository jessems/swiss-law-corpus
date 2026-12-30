"""Command line: python3 -m swisslaw <command>

  sources                              list the sources and whether each is due
  sync [--due | --source S ...] [--budget-minutes M] [--no-catalog] [--full] [--limit N]
                                       refresh catalogs and fetch new versions
  native [--source S ...] [--again]    replace PDF text of acts in force by structured text (LexWork, PDF tags)
  past [--source S ...] [--again]      the same for past law (LexWork, Vaud, ODAT)
  build                                rebuild the `laws` branch from the recorded versions
  articles                             count article headings per source (data/articles.json; needs the texts)
  coverage                             write data/coverage.json, COVERAGE.md and SOURCES.md
  subjects                             refresh the federal chapter titles (cantons: at every full catalog refresh)
  site [--out DIR]                     write the dashboard (default _site/)
  text JURISDICTION NUMBER LANG [--on YYYY-MM-DD]
                                       print one act's text (from the `laws` branch)
"""
from __future__ import annotations

import argparse
import json
import signal
import sys
import time

from . import corpus, coverage, fedlex, history, native, past, site, sources, subjects, sync


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="swisslaw")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sources")
    s = sub.add_parser("sync")
    s.add_argument("--due", action="store_true", help="only the sources whose turn it is (data/schedule.json)")
    s.add_argument("--source", action="append", default=[], help="fedlex or cantons/<ct>; repeatable")
    s.add_argument("--budget-minutes", type=float, default=330)
    s.add_argument("--no-catalog", action="store_true", help="fetch pending versions without refreshing the catalog")
    s.add_argument("--full", action="store_true", help="full catalog refresh for cantons")
    s.add_argument("--limit", type=int, help="fetch at most N versions per source")
    v = sub.add_parser("native")
    w = sub.add_parser("past")
    for x in (v, w):
        x.add_argument("--source", action="append", default=[], help="cantons/<ct>; repeatable")
        x.add_argument("--budget-minutes", type=float, default=330)
        x.add_argument("--limit", type=int)
        x.add_argument("--again", action="store_true", help="also what was tried before")
    sub.add_parser("build")
    sub.add_parser("articles")
    sub.add_parser("coverage")
    sub.add_parser("subjects")
    w = sub.add_parser("site")
    w.add_argument("--out", default="_site")
    t = sub.add_parser("text")
    t.add_argument("jurisdiction")
    t.add_argument("number")
    t.add_argument("lang")
    t.add_argument("--on")
    a = ap.parse_args(argv)

    def stop(signum, frame):
        sync.STOP.set()
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    if a.cmd == "sources":
        d = set(sync.due())
        for src in sync.all_sources():
            print(src, "due" if src in d else "-")
    elif a.cmd == "sync":
        srcs = a.source or (sync.due() if a.due else sync.all_sources())
        rep = sync.sync(srcs, a.budget_minutes, catalog=not a.no_catalog, full=a.full, limit=a.limit)
        print(json.dumps(rep, indent=1))
    elif a.cmd in ("native", "past"):
        for src in a.source or [s for s in sync.all_sources() if s != "fedlex"]:
            got = (native if a.cmd == "native" else past).upgrade(src, time.time() + a.budget_minutes * 60, a.limit, again=a.again)
            if got:
                print(src, json.dumps(got, ensure_ascii=False), flush=True)
    elif a.cmd == "build":
        print(json.dumps(history.build(), indent=1))
    elif a.cmd == "coverage":
        print(json.dumps(coverage.write()["total"], indent=1))
        sources.write_md()
    elif a.cmd == "articles":
        print(json.dumps(sources.count_articles(), indent=1))
    elif a.cmd == "subjects":
        subjects.save_federal(fedlex.subject_titles())
    elif a.cmd == "site":
        print(site.write(a.out))
    elif a.cmd == "text":
        out = corpus.text(a.jurisdiction, a.number, a.lang, on=a.on)
        if out is None:
            print("not found", file=sys.stderr)
            return 1
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
