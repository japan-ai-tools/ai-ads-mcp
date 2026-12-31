#!/usr/bin/env python3
"""Small client for the hosted API "AI Chat Ads Data" on RapidAPI. No packages to install.

  python client.py stats
  python client.py check typeform.com hubspot.com
  python client.py check --file clients.csv --column website --out result.csv
  python client.py companies --country JP --limit 5

The key is read from the environment variable RAPIDAPI_KEY. It is never printed or saved."""
import argparse, contextlib, csv, http.client, json, os, signal, ssl, sys, urllib.error, urllib.parse, urllib.request

HOST = "ai-chat-ads-data-companies-leads-and-checker.p.rapidapi.com"
BASE = f"https://{HOST}"
PAGE = "https://rapidapi.com/japanaitools/api/ai-chat-ads-data-companies-leads-and-checker"
COLUMNS = ["domain", "companyName", "country", "business", "chatgptAds", "otherAds", "firstSeen", "notThereOn", "goneOn", "readOn", "lastSeen", "problem"]

MAYBE = " Your plan may already have counted this request, so sending it again can use one more."

class Problem(Exception):
    """Something the user can fix, in plain words. lost: the request went out but no usable answer came back, so the plan may have counted it."""
    def __init__(self, text, lost=False): super().__init__(text + MAYBE if lost else text); self.lost = lost

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None          # the key must never travel to another address

def call(path, key, **query):
    if not key.isascii() or not key.isprintable() or " " in key: raise Problem("RAPIDAPI_KEY holds letters that no key has. Copy the key again.")
    try: url = f"{BASE}/{path}?" + urllib.parse.urlencode({k: v for k, v in query.items() if v not in (None, "")})
    except UnicodeError: raise Problem("The request holds letters that cannot be sent.")
    request = urllib.request.Request(url, headers={"X-RapidAPI-Key": key, "X-RapidAPI-Host": HOST, "Accept": "application/json"})
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=30) as r: got = json.load(r)
        got = json.loads(json.dumps(got, ensure_ascii=False).encode("utf-8", "replace"))          # half a letter in a name must not stop the writing later
    except urllib.error.HTTPError as e:
        try: said = json.load(e); said = str(said.get("error") or said.get("message") or "")
        except (ValueError, AttributeError, OSError, http.client.HTTPException): said = ""
        except KeyboardInterrupt: raise KeyboardInterrupt("sent")
        if e.code in (401, 403): raise Problem(f"The key was not accepted. Pick a plan (there is a free one) on {PAGE} and check RAPIDAPI_KEY. {said}".strip())
        if e.code == 429: raise Problem(f"The number of requests in your plan is used up, or they came too fast. {said} Your plan and the larger ones: {PAGE}".replace("  ", " "))
        raise Problem(said or f"The service answered with error {e.code}.", lost=e.code >= 500 or not said)
    except KeyboardInterrupt: raise KeyboardInterrupt("sent")
    except (OSError, http.client.HTTPException, ValueError) as e:
        if isinstance(getattr(e, "reason", e), ssl.SSLCertVerificationError): raise Problem("Python on this computer could not check the certificate of the service, so nothing was sent. On a Mac with Python from python.org, open 'Install Certificates.command' in the Python folder under Applications, then try again. On a company network, ask IT which certificate Python needs.")
        if isinstance(e, urllib.error.URLError): raise Problem("The service could not be reached, so this request was most likely not counted. Check your internet connection and try again.")          # urllib wraps only what goes wrong before the answer
        raise Problem("The request was sent, but the answer took too long or broke off.", lost=True)
    if not isinstance(got, dict) or path == "check" and not isinstance(got.get("results"), list) or path in ("companies", "started", "stopped") and not isinstance(got.get("companies"), list): raise Problem("The service gave an answer this program does not know. Please look for a newer version of it.", lost=True)
    return got

def from_file(name, column):
    try:
        with open(name, newline="", encoding="utf-8-sig") as f:
            if not column: return [line.strip() for line in f if line.strip()]
            rows = csv.DictReader(f)
            if column not in (rows.fieldnames or []): raise Problem(f"The file has no column '{column}'. It has: {', '.join(rows.fieldnames or ['nothing'])}.")
            return [r[column].strip() for r in rows if (r[column] or "").strip()]
    except (OSError, UnicodeDecodeError): raise Problem(f"The file '{name}' could not be read. Save it as CSV or text in UTF-8.")

def cell(v):
    v = " ".join(v) if isinstance(v, list) else "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v          # a spreadsheet must not run text from a website

def table(f, rows):
    out = csv.writer(f, lineterminator="\n"); out.writerow(COLUMNS)
    for r in rows: out.writerow([cell(r.get(c) if c != "domain" else r.get("domain") or r.get("input")) for c in COLUMNS])

@contextlib.contextmanager
def no_stop():
    """Ctrl+C waits for a moment: answers that the plan has paid for are written to the end."""
    try: old = signal.signal(signal.SIGINT, signal.SIG_IGN)
    except ValueError: yield; return          # only the main thread can do this
    try: yield
    finally: signal.signal(signal.SIGINT, old)

def show(rows, form, whole):
    """True when the answers went where the user wanted them."""
    with no_stop(): return put(rows, form, whole)

def put(rows, form, whole):
    as_csv, out = form
    if out:
        try: out.seek(0); out.truncate(); table(out, rows); out.flush()
        except OSError as e:
            with contextlib.suppress(OSError): out.close()
            table(sys.stdout, rows); print(f"The file '{out.name}' could not be written ({e.strerror}). Your answers are printed here instead: copy them.", file=sys.stderr); return False
        print(f"{len(rows)} rows written to {out.name}", file=sys.stderr)
    elif as_csv: table(sys.stdout, rows)
    else: print(json.dumps(whole, indent=2, ensure_ascii=False))
    return True

def open_out(name, source, rest=False):
    """Opened before the first request, so that a locked file or a wrong folder costs nothing. The mark at the start tells Excel that it is UTF-8."""
    try:
        if os.path.exists(name) and source and os.path.exists(source) and os.path.samefile(name, source): raise Problem("--out is the same file as --file. Give another name.")
        if rest and os.path.exists(name) and os.path.getsize(name) > 3: raise Problem(f"The file '{name}' already holds something, maybe the first part of your answers. Give another name after --out.")
        return open(name, "a+", newline="", encoding="utf-8-sig")
    except OSError: raise Problem(f"The file '{name}' could not be written. Close it in other programs, and check the folder.")

def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")          # on Windows, names in Japanese or Greek would stop the program
    p = argparse.ArgumentParser(description="Which companies are set up for ads in AI chat?"); s = p.add_subparsers(dest="what", required=True)
    s.add_parser("stats", help="totals of the record")
    c = s.add_parser("check", help="look up websites: 10 per request"); c.add_argument("websites", nargs="*"); c.add_argument("--file"); c.add_argument("--column", help="column name when the file is a CSV"); c.add_argument("--max-requests", type=int, default=5, help="stop before using more requests than this (default 5)"); c.add_argument("--start-at", type=int, default=1, metavar="N", help="go on with website number N of the same list, after a run that stopped halfway")
    for name in ("companies", "started", "stopped"):
        l = s.add_parser(name, help="one page of a list, one request")
        for o, h in (("country", "two-letter codes, for example US,GB"), ("business", "for example online-store"), ("otherAds", "sites that carry at least one of these tags, for example meta,tiktok"), ("cursor", "nextCursor of the last answer")): l.add_argument("--" + o, help=h)
        l.add_argument("--siteSize", choices=["all", "top_100000", "top_10000"]); l.add_argument("--limit", type=int, default=50, help="companies per request: up to 10 on the free plan, up to 50 on paid plans (default: as many as your plan gives)")
        if name != "companies": l.add_argument("--days", type=int)
    for x in s.choices.values(): x.add_argument("--csv", action="store_true", help="print a table"); x.add_argument("--out", metavar="FILE", help="write the table to a file that Excel opens correctly")
    a = vars(p.parse_args(argv)); what, as_csv, out = a.pop("what"), a.pop("csv"), a.pop("out")
    key = os.environ.get("RAPIDAPI_KEY", "").strip()
    try:
        if not key: raise Problem(f"Set RAPIDAPI_KEY first. You get a key with the free plan on {PAGE}")
        if what == "check":
            sites = list(dict.fromkeys(a["websites"] + (from_file(a["file"], a["column"]) if a["file"] else [])))
            if not sites: raise Problem("Give at least one website, for example: python client.py check typeform.com")
            if bad := next((x for x in sites if "," in x), None): raise Problem(f"'{bad[:60]}' holds a comma. For a CSV file, add --column with the name of the column.")
            total, first = len(sites), a["start_at"]
            if not 1 <= first <= total: raise Problem(f"--start-at must be a number from 1 to {total}, the length of your list without repeats.")
            sites = sites[first - 1:]; need = (len(sites) + 9) // 10
            if need > a["max_requests"]: raise Problem(f"{len(sites)} websites need {need} requests of your plan. Add --max-requests {need} if that is fine.")
            form = (as_csv, open_out(out, a["file"], first > 1) if out else None); rows, day = [], None
            for k in range(0, len(sites), 10):
                try: got = call("check", key, domain=",".join(sites[k:k + 10]))
                except (Problem, KeyboardInterrupt) as e:
                    if isinstance(e, KeyboardInterrupt): e = Problem("You stopped the program.", lost=bool(e.args))
                    if not rows: raise e
                    good = show(rows, form, {"recordDay": day, "results": rows})          # what the plan has paid for is never thrown away
                    saved, other = (f"in {out}", " and another file name after --out") if out and good else ("printed above", " (did you save them with > ? Then use another file name)" if as_csv else "")
                    raise Problem(f"Stopped after website {first + k - 1} of {total} different ones. {e}\nThe answers so far are {saved}. To get only the rest, run the same command again with --start-at {first + k}{other}.")
                rows += got["results"]; day = got.get("recordDay")
            return 0 if show(rows, form, {"recordDay": day, "results": rows}) else 1
        elif what == "stats":
            if as_csv or out: raise Problem("'stats' has no CSV form.")
            show([], (False, None), call("stats", key))
        else:
            form = (as_csv, open_out(out, None) if out else None); got = call(what, key, **a); good = show(got["companies"], form, got)
            if (as_csv or out) and got.get("nextCursor"): print(f"There are more. Next page: --cursor {got['nextCursor']}", file=sys.stderr)
            return 0 if good else 1
    except Problem as e: print(e, file=sys.stderr); return 1
    except KeyboardInterrupt as e: print("Stopped." + (MAYBE if e.args else ""), file=sys.stderr); return 130
    return 0

if __name__ == "__main__": sys.exit(main())
