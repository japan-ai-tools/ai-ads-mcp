#!/usr/bin/env python3
"""MCP server (stdio) for AI Chat Ads Data. One file next to client.py, no packages to install.
The key is read from the environment variable RAPIDAPI_KEY. It is never printed, and it is only sent to the RapidAPI address of this API."""
import json, os, sys
import client

LIST = {"country": {"type": "string", "description": "Two-letter country codes, separated by commas, for example US,GB"},
        "business": {"type": "string", "description": "Line of business, for example online-store or software-and-apps. With an unknown name you get an error that names all valid ones"},
        "otherAds": {"type": "string", "description": "Only companies that also carry at least one of these ad tags, for example meta,tiktok. For companies that carry all of them, compare the otherAds field of the answer"},
        "siteSize": {"type": "string", "enum": ["all", "top_100000", "top_10000"], "description": "How well known the website is. top_10000 keeps only the best-known websites. Default all"},
        "limit": {"type": "integer", "minimum": 1, "maximum": 50, "description": "Companies per answer: up to 10 on the free plan (default 10), up to 50 on paid plans (default 25). Each answer uses 1 request, whatever the number"},
        "cursor": {"type": "string", "description": "nextCursor of the last answer, for the next page"}}
DAYS = {"days": {"type": "integer", "minimum": 1, "maximum": 365, "description": "How many days to look back (default 30)"}}
NAME, VERSION, NEW = "ai-ads-mcp", "1.0.4", "2026-07-28"
KNOWN = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")          # versions that start with a handshake
RULE = " Uses 1 request of the user's monthly plan."
def tool(name, title, text, props, need=()):
    return {"name": name, "title": title, "description": text + RULE, "inputSchema": {"type": "object", "properties": props, "required": list(need), "additionalProperties": False}, "annotations": {"readOnlyHint": True}}
TOOLS = [
    tool("check_websites", "Check websites", "Use this when the user names the companies. Look up whether company websites carry the ChatGPT ads (OpenAI ads) tag, and which other ad tags they carry. 'seen' means set up, not that an ad is running. 'not_covered' means not in the record, not 'no ads'.",
         {"websites": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 10, "description": "Up to 10 websites, for example typeform.com"}}, ["websites"]),
    tool("list_companies", "List companies", "Use this to find companies the user does not know yet. Lists companies whose website carries the ChatGPT ads tag, by country, line of business and other ad tags. Each row has the website, country, line of business, other ad tags and the first day we saw the tag. When the user already has the names, use check_websites. For only the recent ones, use list_started. For the next page send nextCursor of the answer as cursor.", LIST),
    tool("list_started", "Companies that started", "Use this when the user asks who is new to ChatGPT ads. Lists companies whose website had no ChatGPT ads tag when we read it before and has it now, newest first. notThereOn is a day we saw the website without the tag, firstSeen the first day we saw it with the tag. For all companies with the tag, new or not, use list_companies. The list can be empty: then 'note' says why.", {**LIST, **DAYS}),
    tool("list_stopped", "Companies that stopped", "Use this when the user asks who took the ChatGPT ads tag off their website. Lists companies whose tag was there before and was then missing on two later looks, on different days, newest first. goneOn is the day we counted it as gone. It does not prove that the company stopped advertising: the tag can have moved to another page. The list can be empty: then 'note' says why.", {**LIST, **DAYS}),
    tool("get_totals", "Totals", "Use this for market questions such as 'how many companies in Germany are set up'. Only numbers, no company names: how many companies in the record carry the ChatGPT ads tag, by country, line of business and other ad tags, and recordDay, the day of the numbers. For names, use list_companies.", {})]
PATHS = {"list_companies": "companies", "list_started": "started", "list_stopped": "stopped", "get_totals": "stats"}

def use(name, a):
    spec = next(t for t in TOOLS if t["name"] == name)
    if not isinstance(a, dict): raise client.Problem("The arguments must be an object.")
    if odd := [k for k in a if k not in spec["inputSchema"]["properties"]]: raise client.Problem(f"'{odd[0][:40]}' is not known. Use: {', '.join(spec['inputSchema']['properties']) or 'no arguments'}.")
    a = {k: int(v) if isinstance(v, float) and v.is_integer() else ",".join(map(str, v)) if isinstance(v, list) and k != "websites" else v for k, v in a.items()}          # some assistants send 10.0 or a list
    key = os.environ.get("RAPIDAPI_KEY", "").strip()
    if not key: raise client.Problem(f"RAPIDAPI_KEY is not set. The free plan on {client.PAGE} gives a key. Put it in the settings of this server, not in the chat.")
    if name != "check_websites": return client.call(PATHS[name], key, **a)
    sites = a.get("websites")
    if not isinstance(sites, list) or not all(isinstance(x, str) and x.strip() and "," not in x for x in sites): raise client.Problem("'websites' must be a list such as [\"typeform.com\"].")
    sites = list(dict.fromkeys(x.strip() for x in sites))
    if not 1 <= len(sites) <= 10: raise client.Problem("Send 1 to 10 websites at a time.")
    return client.call("check", key, domain=",".join(sites))

def answer(m):
    """The reply to one message, or None when it needs none."""
    if not isinstance(m, dict) or "method" not in m: return None if isinstance(m, dict) and "id" in m else {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Not a request"}}
    if "id" not in m: return None          # a notification
    p = m.get("params") if isinstance(m.get("params"), dict) else {}
    def bad(code, text, **data): return {"jsonrpc": "2.0", "id": m["id"], "error": {"code": code, "message": text, **data}}
    meta = p.get("_meta") if isinstance(p.get("_meta"), dict) else {}; asks = meta.get("io.modelcontextprotocol/protocolVersion")
    new = asks is not None or m["method"] == "server/discover"          # since 2026-07-28 every request names its version and there is no handshake
    if new:
        if not isinstance(asks, str) or not isinstance(meta.get("io.modelcontextprotocol/clientCapabilities"), dict): return bad(-32602, "protocolVersion or clientCapabilities is missing in _meta")
        if asks != NEW: return bad(-32022, "Unsupported protocol version", data={"supported": [NEW, *KNOWN], "requested": asks})
    def ok(r, keep=False):
        if new: r = {"resultType": "complete", **r, **({"ttlMs": 3600000, "cacheScope": "public"} if keep else {}), "_meta": {"io.modelcontextprotocol/serverInfo": {"name": NAME, "version": VERSION}}}
        return {"jsonrpc": "2.0", "id": m["id"], "result": r}
    if m["method"] == "server/discover": return ok({"supportedVersions": [NEW, *KNOWN], "capabilities": {"tools": {}}}, True)
    if m["method"] == "initialize" and not new:
        asked = p.get("protocolVersion")
        return ok({"protocolVersion": asked if asked in KNOWN else KNOWN[0], "capabilities": {"tools": {}}, "serverInfo": {"name": NAME, "version": VERSION}})
    if m["method"] == "ping" and not new: return ok({})
    if m["method"] == "tools/list": return ok({"tools": TOOLS}, True)
    if m["method"] == "tools/call":
        if not any(t["name"] == p.get("name") for t in TOOLS): return bad(-32602, "Unknown tool. Use: " + ", ".join(t["name"] for t in TOOLS))
        try: return ok({"content": [{"type": "text", "text": json.dumps(use(p.get("name"), p.get("arguments") or {}), ensure_ascii=False)}]})
        except client.Problem as e: return ok({"content": [{"type": "text", "text": str(e) + (" Tell the user, and ask before you send it again." if e.lost else "")}], "isError": True})          # an assistant must not spend the plan on repeats by itself
    return bad(-32601, "Method not found")

def main():
    for s in (sys.stdin, sys.stdout): s.reconfigure(encoding="utf-8", errors="replace")          # odd letters must not stop the server
    for line in sys.stdin:
        if not line.strip(): continue
        try: r = answer(json.loads(line))
        except ValueError: r = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Not JSON"}}
        if r is not None: print(json.dumps(r, ensure_ascii=False), flush=True)

if __name__ == "__main__": main()
