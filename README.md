# AI Ads MCP: find companies that are set up for ChatGPT ads

**Which of your clients or leads have already prepared for ChatGPT ads?** Give this tool a list of websites. You get a table back: who carries the ChatGPT ads tag, which other ad networks they use, and the day we first saw it.

Works in Claude, Cursor and other assistants (MCP), or from the command line. The free plan covers 200 websites a month.

![Bar chart: of 19,823 companies set up for ChatGPT ads, 69.6% also carry the Google Ads tag, 54.0% Microsoft Ads, 42.7% LinkedIn, 30.3% TikTok and 20.9% Reddit](assets/chatgpt-ads-numbers.svg)

**[Get a free key](https://rapidapi.com/japanaitools/api/ai-chat-ads-data-companies-leads-and-checker/pricing)**, or look at the [full numbers](chatgpt-ads-numbers.md) first. No key needed for those.

## What you can ask

> Which of these ten clients are set up for ChatGPT ads?

> List online stores in the UK that are set up for ChatGPT ads and also use TikTok.

> Show me five software companies in Japan that are set up for ChatGPT ads.

Two real rows from the answer (record of 28 December 2026):

| `domain` | `country` | `chatgptAds` | `otherAds` | `firstSeen` |
|---|---|---|---|---|
| zoom.us | US | seen | google_ads meta microsoft tiktok linkedin reddit x spotify amazon stackadapt mntn | 2026-12-26 |
| hubspot.com | US | seen | google_ads meta microsoft tiktok linkedin reddit x spotify amazon mntn | 2026-12-26 |

A tag shows that a company is **set up**. It does not prove that an ad is running.

## Who it helps

- **You run ads for clients.** See which accounts have started and which have not, before the client asks you.
- **You are looking for your first clients.** Start with [this free guide](find-first-clients.md): a list of 30 businesses, and how to check each one.
- **You sell to advertisers.** Begin with companies that already try new ad channels.

## Start in 3 steps

1. Choose the free plan on [RapidAPI](https://rapidapi.com/japanaitools/api/ai-chat-ads-data-companies-leads-and-checker/pricing) and copy your key.
2. Get the files: `git clone https://github.com/japan-ai-tools/ai-ads-mcp`, or *Code > Download ZIP* on this page. Open a terminal in that folder.
3. Look up two websites. You need Python 3.9 or newer and nothing else:

```bash
export RAPIDAPI_KEY=your_key          # Windows PowerShell: $env:RAPIDAPI_KEY="your_key"
python client.py check typeform.com hubspot.com
```

Then try your own list:

```bash
python client.py check --file clients.csv --column website --out result.csv
```

`result.csv` opens in Excel with the right letters, also on Windows.

## Use it in Claude, Cursor or another assistant

**Claude Desktop:** download `ai-ads-mcp.mcpb` from [Releases](https://github.com/japan-ai-tools/ai-ads-mcp/releases/latest) and open it. Claude asks for your key. Your computer needs Python 3.9 or newer.

**Other assistants:** add `mcp_server.py` to the settings, with the full path on your computer:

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

On some computers the command is `python3`.

| Tool | What it does |
|---|---|
| `check_websites` | looks up 1 to 10 websites |
| `list_companies` | lists companies by country, line of business and other ad tags |
| `list_started`, `list_stopped` | companies that added or removed the tag lately |
| `get_totals` | totals by country and line of business |

Every call uses 1 request. Your key stays in your settings and is only sent to the address of this API.

## Is the free plan enough?

| Websites you check in a month | Requests | Plan |
|---|---|---|
| up to 200 | 20 | Basic, free |
| up to 500 | 50 | Pro, $19 |
| up to 2,000 | 200 | Ultra, $49 |
| up to 7,500 | 750 | Mega, $149 |

Stay on the free plan if you check a short client list now and then. A paid plan makes sense when you check a long list every month, or want longer lists of companies: one request returns up to 10 companies on the free plan and up to 50 on a paid one (`--limit 50`).

When the requests are used up, the API stops until the next month. It does not add extra requests to your bill. `check` also stops before it needs more than 5 requests, and tells you how many it would take. Prices are from 30 December 2026. The [pricing page](https://rapidapi.com/japanaitools/api/ai-chat-ads-data-companies-leads-and-checker/pricing) has the current ones, and a small RapidAPI fee for traffic above 10 GB a month.

**If an answer gets lost on the way:** a request can be counted by your plan even when its answer never reaches you, for example when your connection drops. This program does not send it again by itself. It tells you, keeps the answers that did arrive, and prints how to go on with only the rest of your list:

```bash
python client.py check --file clients.csv --column website --start-at 11 --out rest.csv
```

## All commands

| You want | Command | Requests |
|---|---|---|
| Look up companies you know | `python client.py check a.com b.com` | 1 per 10 websites |
| Look up a CSV | `python client.py check --file clients.csv --column website --out result.csv` | 1 per 10 websites |
| Find companies in a country | `python client.py companies --country JP --limit 5` | 1 |
| Companies that added the tag lately | `python client.py started --days 30` | 1 |
| Totals by country and line of business | `python client.py stats` | 1 |

`--otherAds meta,tiktok` keeps companies that carry at least one of the two.

## Read the answer correctly

| `chatgptAds` | Meaning |
|---|---|
| `seen` | the tag was there when we read the website |
| `not_seen` | the tag was not there. It can be on other pages, or load only after cookie consent |
| `gone` | it was there before and was missing on two later looks |
| `not_covered` | we have no reading of this website. This does not mean "no ads" |

- The record covers about 1 million websites whose home page we could read (1,057,956 on 28 December 2026). It leans toward better-known websites, so many small local shops are missing.
- `firstSeen` is the day we first saw the tag. Our record began on 26 December 2026, so a company may have started earlier. If `notThereOn` is empty, we never saw the website without the tag.
- `readOn` is the day the website was read.
- `otherAdsNotChecked` lists networks we had not started to look for on that day.
- `started` can be empty: it fills only after the same websites were read more than once.

**Not included:** the ads themselves, what a company spends, emails, phone numbers or names of people.

## For AI agents

`SKILL.md` tells an assistant without MCP when to use this and how to report the answer.

## Questions

Something unclear, or a column you miss? [Open an issue](https://github.com/japan-ai-tools/ai-ads-mcp/issues).

We made both this client and the API behind it. The code here is under the MIT license. The data that the API returns, the full record and the program that builds it are not part of this repository.

The list of websites is based on [Majestic Million](https://majestic.com/reports/majestic-million) ([CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)), with some sites removed, and on [Common Crawl](https://commoncrawl.org/). Independent product. Not affiliated with, endorsed by or sponsored by OpenAI or any other company named here.
