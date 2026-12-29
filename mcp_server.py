#!/usr/bin/env python3
"""MCP server (stdio) for AI Chat Ads Data. One file next to client.py, no packages to install.
The key is read from the environment variable RAPIDAPI_KEY. It is never printed, and it is only sent to the RapidAPI address of this API."""
import json, os, sys
import client

LIST = {"country": {"type": "string", "description": "Two-letter country codes, separated by commas, for example US,GB"},
        "business": {"type": "string", "description": "Line of business, for example online-store or software-and-apps. With an unknown name you get an error that names all valid ones"},
        "otherAds": {"type": "string", "description": "Only companies that also carry at least one of these ad tags, for example meta,tiktok. For companies that carry all of them, compare the otherAds field of the answer"},
        "siteSize": {"type": "string", "enum": ["all", "top_100000", "top_10000"]},
        "limit": {"type": "integer", "minimum": 1, "maximum": 50, "description": "Up to 10 on the free plan. Default 10"},
        "cursor": {"type": "string", "description": "nextCursor of the last answer, for the next page"}}
DAYS = {"days": {"type": "integer", "minimum": 1, "maximum": 365, "description": "How many days to look back"}}
RULE = " Uses 1 request of the user's monthly plan."
def tool(name, text, props, need=()):
    return {"name": name, "description": text + RULE, "inputSchema": {"type": "object", "properties": props, "required": list(need), "additionalProperties": False}, "annotations": {"readOnlyHint": True}}
TOOLS = [
    tool("check_websites", "Look up whether company websites carry the ChatGPT ads (OpenAI ads) tag, and which other ad tags they carry. 'seen' means set up, not that an ad is running. 'not_covered' means not in the record, not 'no ads'.",
         {"websites": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 10, "description": "Up to 10 websites, for example typeform.com"}}, ["websites"]),
    tool("list_companies", "List companies whose website carries the ChatGPT ads tag, by country, line of business and other ad tags.", LIST),
    tool("list_started", "List companies that added the ChatGPT ads tag lately. Can be empty.", {**LIST, **DAYS}),
    tool("list_stopped", "List companies where the ChatGPT ads tag was there before and is gone now. Can be empty.", {**LIST, **DAYS}),
    tool("get_totals", "Totals of the record: companies by country, line of business and other ad tags.", {})]
PATHS = {"list_companies": "companies", "list_started": "started", "list_stopped": "stopped", "get_totals": "stats"}

def use(name, a):
    spec = next((t for t in TOOLS if t["name"] == name), None)
    if not spec: raise client.Problem(f"There is no tool '{str(name)[:40]}'.")
    if not isinstance(a, dict): raise client.Problem("The arguments must be an object.")
    if odd := [k for k in a if k not in spec["inputSchema"]["properties"]]: raise client.Problem(f"'{odd[0][:40]}' is not known. Use: {', '.join(spec['inputSchema']['properties']) or 'no arguments'}.")
    a = {k: int(v) if isinstance(v, float) and v.is_integer() else ",".join(map(str, v)) if isinstance(v, list) and k != "websites" else v for k, v in a.items()}          # some assistants send 10.0 or a list
    key = os.environ.get("RAPIDAPI_KEY", "").strip()
    if not key: raise client.Problem(f"RAPIDAPI_KEY is not set. The free plan on {client.PAGE} gives a key. Put it in the settings of this server, not in the chat.")
    if name != "check_websites": return client.call(PATHS[name], key, **({"limit": 10, **a} if name != "get_totals" else {}))
    sites = a.get("websites")
    if not isinstance(sites, list) or not all(isinstance(x, str) and x.strip() and "," not in x for x in sites): raise client.Problem("'websites' must be a list such as [\"typeform.com\"].")
    sites = list(dict.fromkeys(x.strip() for x in sites))
    if not 1 <= len(sites) <= 10: raise client.Problem("Send 1 to 10 websites at a time.")
    return client.call("check", key, domain=",".join(sites))

def answer(m):
    """The reply to one message, or None when it needs none."""
    if not isinstance(m, dict) or "method" not in m: return None if isinstance(m, dict) and "id" in m else {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Not a request"}}
    if "id" not in m: return None          # a notification
    p, ok = m.get("params") if isinstance(m.get("params"), dict) else {}, lambda r: {"jsonrpc": "2.0", "id": m["id"], "result": r}
    if m["method"] == "initialize":
        known = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"); asked = p.get("protocolVersion")
        return ok({"protocolVersion": asked if asked in known else known[0], "capabilities": {"tools": {}}, "serverInfo": {"name": "ai-ads-mcp", "version": "1.0.1"}})
    if m["method"] == "ping": return ok({})
    if m["method"] == "tools/list": return ok({"tools": TOOLS})
    if m["method"] == "tools/call":
        try: return ok({"content": [{"type": "text", "text": json.dumps(use(p.get("name"), p.get("arguments") or {}), ensure_ascii=False)}]})
        except client.Problem as e: return ok({"content": [{"type": "text", "text": str(e)}], "isError": True})
    return {"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32601, "message": "Method not found"}}

def main():
    for s in (sys.stdin, sys.stdout): s.reconfigure(encoding="utf-8", errors="replace")          # odd letters must not stop the server
    for line in sys.stdin:
        if not line.strip(): continue
        try: r = answer(json.loads(line))
        except ValueError: r = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Not JSON"}}
        if r is not None: print(json.dumps(r, ensure_ascii=False), flush=True)

if __name__ == "__main__": main()
