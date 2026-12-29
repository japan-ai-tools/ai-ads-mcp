# AI Ads MCP: find companies that are set up for ChatGPT ads

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-japan-ai-tools-ai-ads-mcp-9683df62/badge.svg)](https://www.tensorblock.co/mcp/servers/github-japan-ai-tools-ai-ads-mcp-9683df62)

Look up company websites, a CSV of clients or leads, or a whole country. You get back who carries the measurement tag for ChatGPT ads, and which other ad tags (Google, Meta, TikTok, LinkedIn, Reddit and more) are on the same site.

Use it as an **MCP server** in Claude, Cursor and other assistants, from the command line, or as a skill. It is a small client for the hosted API **AI Chat Ads Data**.

What you get, two real rows from our record of 2026-12-28:

| `domain` | `country` | `chatgptAds` | `otherAds` | `firstSeen` |
|---|---|---|---|---|
| zoom.us | US | seen | google_ads meta microsoft tiktok linkedin reddit x spotify amazon stackadapt mntn | 2026-12-26 |
| hubspot.com | US | seen | google_ads meta microsoft tiktok linkedin reddit x spotify amazon mntn | 2026-12-26 |

A tag shows that a company is **set up**. It does not prove that an ad is running. `firstSeen` is the day we first saw the tag. Our record began on 2026-12-26, so these companies may have started earlier. The record covers about 900,000 websites. A website outside it comes back as `not_covered`.

Who uses it: agencies that want to know which clients and leads already prepare for ads in AI chat, and sales teams that sell to advertisers.

## Try it

1. Pick the free plan on [RapidAPI](https://rapidapi.com/japanaitools/api/ai-chat-ads-data-companies-leads-and-checker). It has 20 requests per month (December 2026). One request looks up 10 websites or lists 10 companies.
2. Get the files: `git clone https://github.com/japan-ai-tools/ai-ads-mcp`, or use *Code > Download ZIP* on this page. Open a terminal in that folder.
3. Set your key and look up two websites. Python 3.9 or newer, nothing to install:

```bash
export RAPIDAPI_KEY=your_key          # Windows PowerShell: $env:RAPIDAPI_KEY="your_key"
python client.py check typeform.com hubspot.com
```

## Use it in Claude, Cursor or another assistant (MCP)

**Claude Desktop:** download `ai-ads-mcp.mcpb` from [Releases](https://github.com/japan-ai-tools/ai-ads-mcp/releases/latest) and open it. Claude asks for your RapidAPI key. Your computer needs Python 3.9 or newer.

**Other assistants:** `mcp_server.py` is one file next to `client.py`. Nothing to install. Add it to the settings of your assistant, with the full path on your computer:

```json
{
  "mcpServers": {
    "ai-ads": {
      "command": "python",
      "args": ["/full/path/to/mcp_server.py"],
      "env": {"RAPIDAPI_KEY": "your_key"}
    }
  }
}
```

On some computers the command is `python3`. Then ask, for example: *Which of these ten clients are set up for ChatGPT ads?* or *List online stores in the UK that are set up for ChatGPT ads and also use TikTok.*

| Tool | What it does |
|---|---|
| `check_websites` | looks up 1 to 10 websites |
| `list_companies` | lists companies by country, line of business and other ad tags |
| `list_started`, `list_stopped` | companies that added or removed the tag lately |
| `get_totals` | totals by country and line of business |

Every call uses 1 request of your plan. The key stays in your settings and is only sent to the address of this API.

## What you can do on the command line

| You want | Command | Requests |
|---|---|---|
| Totals by country and line of business | `python client.py stats` | 1 |
| Look up companies you know | `python client.py check a.com b.com` | 1 per 10 websites |
| Look up a CSV of clients or leads | `python client.py check --file clients.csv --column website --out result.csv` | 1 per 10 websites |
| Find companies in a country | `python client.py companies --country JP --limit 5` | 1 |
| Companies that added the tag lately | `python client.py started --days 30` | 1 |

`--out` writes a table that Excel opens with the right letters, also on Windows. `--otherAds meta,tiktok` keeps companies that carry at least one of the two.

A long file never uses up your plan by accident: `check` stops before it needs more than 5 requests, and tells you how many it would take.

## Read the answer correctly

| `chatgptAds` | Meaning |
|---|---|
| `seen` | the tag was there when we read the website |
| `not_seen` | the tag was not there. It can be on other pages, or load only after cookie consent |
| `gone` | it was there before and was missing on two later looks |
| `not_covered` | we have no reading of this website. This does not mean "no ads" |

- `check` answers from our record. `readOn` is the day the website was read.
- `otherAdsNotChecked` lists networks we had not started to look for on that day. It does not mean the company does not use them.
- If `notThereOn` is empty, the company may have started long before `firstSeen`.
- `started` can be empty: it fills only after the same websites were read more than once.

## For AI agents

`SKILL.md` tells an assistant without MCP when to use this and how to report the answer.

## What is not here

The ads themselves, what a company spends, emails, phone numbers or names of people. The full record and the program that builds it are not in this repository either.

The hosted API has a free plan and paid plans. We made both the API and this client.

The list of websites is based on [Majestic Million](https://majestic.com/reports/majestic-million) (CC BY 3.0), with some sites removed, and on [Common Crawl](https://commoncrawl.org/).

Independent product. Not affiliated with, endorsed by or sponsored by OpenAI or any other company named here.

The code in this repository is under the MIT license. The data that the API returns is not part of it.
