---
name: ai-ads-check
description: Check whether companies are set up for ChatGPT ads (OpenAI ads) and which other ad tags their websites carry, or list such companies by country and line of business. Use when a user asks if a client, lead or competitor uses ChatGPT ads. Needs a RapidAPI key.
---

# Check who is set up for ChatGPT ads

1. The key must be in the environment variable `RAPIDAPI_KEY`. If it is missing, tell the user that the free plan on https://rapidapi.com/japanaitools/api/ai-chat-ads-data-companies-leads-and-checker gives one. Never ask the user to paste the key into the chat, and never print it.
2. Every request counts against the user's monthly plan. `check` takes 10 websites per request. Tell the user how many requests a long list needs before you add `--max-requests`. If a message says that the plan may already have counted a request, tell the user and ask before you send it again. When a long list stopped halfway, use the `--start-at` number from the message, so that finished websites are not paid for twice.
3. Run one of these:
   - `python client.py check typeform.com hubspot.com`
   - `python client.py check --file clients.csv --column website --out result.csv`
   - `python client.py companies --country US --business online-store --limit 10` (`--otherAds meta,tiktok` keeps sites with at least one of them)
   - `python client.py stats`
4. Report the answer as it is:
   - `seen` = "set up for ChatGPT ads". Never "is advertising now".
   - `not_seen` = "the tag was not on the home page on the day in `readOn`".
   - `not_covered` = "not in the record". Never "no ads".
   - Networks in `otherAdsNotChecked` = "not checked yet". Never "not used".

Do not use this to see the ads, to estimate spending, or to find people's contact details.
