"""A polite HTTP client shared by every scraper in this package.

Rules, enforced here so that no scraper can forget them:

* GET only, one generic User-Agent (override with SWISSLAW_UA), no cookies, no personal data.
* Hosts must be listed in HOSTS. Each entry gives the minimum interval between two requests to that
  host and, optionally, the only path prefixes we may request there.
* Hosts in DENY are never contacted (sz.ch asks crawlers to stay away).
* robots.txt is read before the first request to a host (cached for a week) and obeyed. A host that answers
  "no such file" or "forbidden" has no rules; one that does not answer is not asked for anything (RFC 9309),
  unless we still hold an older copy of its rules.
* A host that failed to answer DOWN_AFTER requests in a row, retries included, is left alone for the rest of the run
  (not Fedlex and LexFind: without them there is nothing to do, so they are asked with patience).
* 429 and 5xx are retried with exponential backoff (Retry-After is honoured); other errors are
  returned to the caller as `None` and logged.
* Every request is appended to <cache>/reqlog.txt: "<unix time> GET <url> <status>".

Standard library only.
"""
from __future__ import annotations

import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from pathlib import Path

UA = os.environ.get("SWISSLAW_UA", "lean-swiss-law research client (max 1 req/s)")

# host -> (minimum seconds between requests, allowed path prefixes or None for any)
HOSTS: dict[str, tuple[float, tuple[str, ...] | None]] = {
    "fedlex.data.admin.ch": (1.05, None),
    "www.lexfind.ch": (1.05, None),
}
DENY = ("sz.ch",)

ROBOTS_MAX_AGE = 7 * 86400
PATIENT = ("fedlex.data.admin.ch", "www.lexfind.ch")
DOWN_AFTER = 4


class Blocked(Exception):
    """The request is not allowed by our host list, the deny list or the host's robots.txt."""


def cache_dir() -> Path:
    d = Path(os.environ.get("SWISSLAW_CACHE", Path(__file__).resolve().parent.parent / ".cache"))
    d.mkdir(parents=True, exist_ok=True)
    return d


_last: dict[str, float] = {}
_lock = threading.Lock()
_robots: dict[str, urllib.robotparser.RobotFileParser] = {}
_silent: dict[str, int] = {}      # host -> failures in a row without any HTTP answer
_status: dict[str, int] = {}      # url -> HTTP error of the last request, for those that failed with one


def last_status(url: str) -> int:
    """The HTTP error `url` was last answered with; 0 when it was not answered with one."""
    return _status.get(url, 0)


def down(host: str) -> bool:
    return host not in PATIENT and _silent.get(host, 0) >= DOWN_AFTER


def _host(url: str) -> str:
    return (urllib.parse.urlparse(url).hostname or "").lower()


def _check_host(url: str) -> None:
    h = _host(url)
    if any(h == d or h.endswith("." + d) for d in DENY):
        raise Blocked(f"host on the deny list: {h}")
    if h not in HOSTS:
        raise Blocked(f"host not in swisslaw.net.HOSTS: {h}")
    prefixes = HOSTS[h][1]
    path = urllib.parse.urlparse(url).path or "/"
    if prefixes is not None and not path.endswith("robots.txt") and not path.startswith(prefixes):
        raise Blocked(f"path not allowed on {h}: {path}")


def _log(url: str, status: str) -> None:
    with _lock, open(cache_dir() / "reqlog.txt", "a") as f:
        f.write(f"{int(time.time())} GET {url} {status}\n")


def _wait(host: str) -> None:
    """Reserve the next start slot for `host` (thread-safe): requests START at most once per interval,
    even when several threads wait for slow responses."""
    with _lock:
        slot = max(time.time(), _last.get(host, 0.0) + HOSTS[host][0])
        _last[host] = slot
    delay = slot - time.time()
    if delay > 0:
        time.sleep(delay)


def _raw_get(url: str, accept: str, tries: int, timeout: float) -> bytes | None:
    host = _host(url)
    delay = 5.0
    for attempt in range(tries):
        if down(host):
            return None
        _wait(host)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            _log(url, "ok")
            _silent[host] = 0
            return data
        except urllib.error.HTTPError as e:
            _log(url, f"http {e.code}")
            _silent[host] = 0
            _status[url] = e.code
            if e.code in (429, 500, 502, 503, 504) and attempt + 1 < tries:
                ra = e.headers.get("Retry-After")
                time.sleep(float(ra) if ra and ra.isdigit() else delay)
                delay = min(delay * 2, 300)
                continue
            return None
        except Exception as e:  # noqa: BLE001 - network errors are logged and retried
            _log(url, f"error {type(e).__name__}")
            _silent[host] = _silent.get(host, 0) + 1
            if attempt + 1 < tries:
                time.sleep(delay)
                delay = min(delay * 2, 300)
    return None


def allowed(rp: urllib.robotparser.RobotFileParser, url: str) -> bool:
    """RFC 9309: the longest matching rule decides, and Allow wins a tie. The standard library takes the first
    match, so "Disallow: /" followed by "Allow: /DATA/" would close the whole site."""
    if rp.disallow_all or rp.allow_all:
        return rp.can_fetch(UA, url)
    agent = UA.split("/")[0].lower()
    entry = next((e for e in rp.entries if e.applies_to(agent)), rp.default_entry)
    if entry is None:
        return True
    p = urllib.parse.urlparse(url)
    target = urllib.parse.unquote((p.path or "/") + ("?" + p.query if p.query else ""))
    best, verdict = -1, True
    for rule in entry.rulelines:
        path = urllib.parse.unquote(rule.path)
        if not path:
            continue
        rx = "".join(".*" if c == "*" else re.escape(c) for c in path.rstrip("$")) + ("$" if path.endswith("$") else "")
        if re.match(rx, target) and (len(path) > best or len(path) == best and rule.allowance):
            best, verdict = len(path), rule.allowance
    return verdict


def robots_ok(url: str) -> bool:
    host = _host(url)
    rp = _robots.get(host)
    if rp is None:
        p = cache_dir() / "robots" / f"{host}.txt"
        if not p.exists() or time.time() - p.stat().st_mtime > ROBOTS_MAX_AGE:
            scheme = urllib.parse.urlparse(url).scheme or "https"
            data = _raw_get(f"{scheme}://{host}/robots.txt", "text/plain", 3, 60)
            if data is None and _silent.get(host):       # no answer at all: not the same as "no rules"
                if not p.exists():
                    raise Blocked(f"no answer from {host}, so its robots.txt is unknown")
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data or b"")
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(p.read_text(errors="replace").splitlines())
        _robots[host] = rp
    return allowed(rp, url)


def get(url: str, accept: str = "*/*", tries: int = 6, timeout: float = 120) -> bytes | None:
    """The body of `url`, or None after the retries are used up or on a non-retryable error."""
    _check_host(url)
    if not robots_ok(url):
        raise Blocked(f"robots.txt disallows {url}")
    return _raw_get(url, accept, tries, timeout)
