#!/usr/bin/env python3
"""Small client for the hosted API "AI Chat Ads Data" on RapidAPI. No packages to install.

  python client.py stats
  python client.py check typeform.com hubspot.com
  python client.py check --file clients.csv --column website --out result.csv
  python client.py companies --country JP --limit 5

The key is read from the environment variable RAPIDAPI_KEY. It is never printed or saved."""
import argparse, csv, http.client, json, os, sys, urllib.error, urllib.parse, urllib.request

HOST = "ai-chat-ads-data-companies-leads-and-checker.p.rapidapi.com"
BASE = f"https://{HOST}"
PAGE = "https://rapidapi.com/japanaitools/api/ai-chat-ads-data-companies-leads-and-checker"
COLUMNS = ["domain", "companyName", "country", "business", "chatgptAds", "otherAds", "firstSeen", "notThereOn", "goneOn", "readOn", "lastSeen", "problem"]

class Problem(Exception):
    """Something the user can fix, in plain words."""

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None          # the key must never travel to another address

def call(path, key, **query):
    try: url = f"{BASE}/{path}?" + urllib.parse.urlencode({k: v for k, v in query.items() if v not in (None, "")})
    except UnicodeError: raise Problem("The request holds letters that cannot be sent.")
    request = urllib.request.Request(url, headers={"X-RapidAPI-Key": key, "X-RapidAPI-Host": HOST, "Accept": "application/json"})
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=30) as r: got = json.load(r)
    except urllib.error.HTTPError as e:
        try: said = json.load(e); said = str(said.get("error") or said.get("message") or "")
        except (ValueError, AttributeError, OSError, http.client.HTTPException): said = ""
        if e.code in (401, 403): raise Problem(f"The key was not accepted. Pick a plan (there is a free one) on {PAGE} and check RAPIDAPI_KEY. {said}".strip())
        if e.code == 429: raise Problem(f"The number of requests in your plan is used up, or they came too fast. {said}".strip())
        raise Problem(said or f"The service answered with error {e.code}. Please try again later.")
    except UnicodeError: raise Problem("RAPIDAPI_KEY holds letters that no key has. Copy the key again.")
    except (OSError, http.client.HTTPException, ValueError): raise Problem("The service could not be reached, or its answer broke off. Please try again later.")
    if not isinstance(got, dict) or path == "check" and not isinstance(got.get("results"), list) or path in ("companies", "started", "stopped") and not isinstance(got.get("companies"), list): raise Problem("The service gave an answer this program does not know. Please look for a newer version of it.")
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

def show(rows, form, whole):
    as_csv, out = form
    if out: out.seek(0); out.truncate(); table(out, rows); out.flush(); print(f"{len(rows)} rows written to {out.name}", file=sys.stderr)
    elif as_csv: table(sys.stdout, rows)
    else: print(json.dumps(whole, indent=2, ensure_ascii=False))

def open_out(name, source):
    """Opened before the first request, so that a locked file or a wrong folder costs nothing. The mark at the start tells Excel that it is UTF-8."""
    try:
        if os.path.exists(name) and source and os.path.exists(source) and os.path.samefile(name, source): raise Problem("--out is the same file as --file. Give another name.")
        return open(name, "a+", newline="", encoding="utf-8-sig")
    except OSError: raise Problem(f"The file '{name}' could not be written. Close it in other programs, and check the folder.")

def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")          # on Windows, names in Japanese or Greek would stop the program
    p = argparse.ArgumentParser(description="Which companies are set up for ads in AI chat?"); s = p.add_subparsers(dest="what", required=True)
    s.add_parser("stats", help="totals of the record")
    c = s.add_parser("check", help="look up websites: 10 per request"); c.add_argument("websites", nargs="*"); c.add_argument("--file"); c.add_argument("--column", help="column name when the file is a CSV"); c.add_argument("--max-requests", type=int, default=5, help="stop before using more requests than this (default 5)")
    for name in ("companies", "started", "stopped"):
        l = s.add_parser(name, help="one page of a list, one request")
        for o, h in (("country", "two-letter codes, for example US,GB"), ("business", "for example online-store"), ("otherAds", "sites that carry at least one of these tags, for example meta,tiktok"), ("cursor", "nextCursor of the last answer")): l.add_argument("--" + o, help=h)
        l.add_argument("--siteSize", choices=["all", "top_100000", "top_10000"]); l.add_argument("--limit", type=int, default=10, help="up to 10 on the free plan")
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
            need = (len(sites) + 9) // 10
            if need > a["max_requests"]: raise Problem(f"{len(sites)} websites need {need} requests of your plan. Add --max-requests {need} if that is fine.")
            form = (as_csv, open_out(out, a["file"]) if out else None); rows, day = [], None
            for k in range(0, len(sites), 10):
                try: got = call("check", key, domain=",".join(sites[k:k + 10]))
                except Problem as e:
                    if not rows: raise
                    show(rows, form, {"recordDay": day, "results": rows}); raise Problem(f"Stopped after {len(rows)} of {len(sites)} websites. {e}")
                rows += got["results"]; day = got.get("recordDay")
            show(rows, form, {"recordDay": day, "results": rows})
        elif what == "stats":
            if as_csv or out: raise Problem("'stats' has no CSV form.")
            show([], (False, None), call("stats", key))
        else:
            form = (as_csv, open_out(out, None) if out else None); got = call(what, key, **a); show(got["companies"], form, got)
            if (as_csv or out) and got.get("nextCursor"): print(f"There are more. Next page: --cursor {got['nextCursor']}", file=sys.stderr)
    except Problem as e: print(e, file=sys.stderr); return 1
    return 0

if __name__ == "__main__": sys.exit(main())
