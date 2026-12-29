# Who is getting ready for ChatGPT ads? Numbers from 19,823 companies

Record of 29 December 2026. We make this record and the paid API behind it.

We read company home pages and look for the measurement tag that OpenAI asks advertisers to add. We found it on the sites of **19,823 companies**, after removing unsafe sites and duplicates.

![Share of the 19,823 companies that also carry another ad tag: Google Ads 69.6%, Microsoft Ads 54.0%, LinkedIn 42.7%, TikTok 30.3%, Reddit 20.9%](assets/chatgpt-ads-numbers.svg)

To find them, we read the home pages of 1,057,956 websites between 26 and 28 December 2026. Websites that we could not open, or that ask not to be read, are not in that number.

## Which other ad networks do they already use?

| Ad tag on the same website | Companies | Share |
|---|---|---|
| Google Ads | 13,800 | 69.6% |
| Microsoft Ads | 10,713 | 54.0% |
| LinkedIn | 8,460 | 42.7% |
| TikTok | 5,999 | 30.3% |
| Reddit | 4,137 | 20.9% |
| Pinterest | 2,948 | 14.9% |
| X | 2,935 | 14.8% |
| Snapchat | 1,529 | 7.7% |

More than half already have the Microsoft Ads tag. If you run search ads for clients on Google and Microsoft, those accounts are a sensible place to ask about ChatGPT ads first.

Meta is not in the table. We are checking again how we count its tag.

## Where are they?

We know the country of 13,391 companies.

| Country | Companies | Share of known |
|---|---|---|
| United States | 3,588 | 26.8% |
| Netherlands | 1,114 | 8.3% |
| United Kingdom | 983 | 7.3% |
| Germany | 875 | 6.5% |
| France | 814 | 6.1% |
| Japan | 740 | 5.5% |
| Spain | 417 | 3.1% |
| Brazil | 407 | 3.0% |
| Poland | 374 | 2.8% |
| India | 371 | 2.8% |

## What do they do?

We know the line of business of 10,817 companies. It is read automatically from the home page, so expect some mistakes.

| Line of business | Companies |
|---|---|
| Software and apps | 3,662 |
| Online stores | 2,755 |
| Travel and hotels | 846 |
| Education | 574 |
| Finance and insurance | 552 |
| Marketing and agencies | 454 |

## Check your own clients

The free plan answers 20 requests a month, with up to 10 websites in each one:

```bash
python client.py check --file clients.csv --column website --out result.csv
```

[Get a free key](https://rapidapi.com/japanaitools/api/ai-chat-ads-data-companies-leads-and-checker), then follow the [README](README.md). It covers 200 websites a month. Paid plans start at $19 for 500 (December 2026).

No clients yet? See [how to find your first ones](find-first-clients.md).

## What these numbers do not say

- A tag means that a company is set up to measure ads. It does not prove that an ad is running.
- We read the home page. A tag on another page, or one that loads after cookie consent, can be missed.
- Well-known websites are over-represented, so this is not an average of the whole web.
- Other companies publish larger lists. Counts differ because the websites and the methods differ.

You may quote these numbers with a link to this page.

The list of websites is based on [Majestic Million](https://majestic.com/reports/majestic-million) ([CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)), with some sites removed, and on [Common Crawl](https://commoncrawl.org/). Independent work, not affiliated with, endorsed by or sponsored by OpenAI or any other company named here.
