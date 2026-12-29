# How to find your first ChatGPT ads clients: build a list of 30 businesses you can check

For freelancers and new agencies who sell ChatGPT ads and do not know whom to contact first. Steps 1 to 4 are free and need no tool of ours. Step 5 uses our own API, which has a free plan and paid plans.

Many guides say: start with businesses that already pay for ads. That makes sense, because they have a budget and know what a campaign is. The guides often stop there, or tell you to ask an AI for a list. An AI can name businesses that do not advertise, or do not exist. So check each one.

## 1. Pick one kind of business and one area

For example: dentists in Leeds, or online stores that sell pet food in Canada. Choose something you know from a job, a client or your family.

## 2. Collect names from ads that are running now

Open the [Meta Ad Library](https://www.facebook.com/ads/library/). Set the country, choose the ad category that covers all ads, and search a word that such a business would use in an ad. Write down the business and its website.

For the EU and the UK, the library also keeps ads from the past year. There, check that the ad is still active before you write it down.

## 3. Check the same website on Google

Open the [Google Ads Transparency Center](https://adstransparency.google.com/), set the country and search for the website. You can [filter by date and location](https://support.google.com/adspolicy/answer/13733850). A recent ad there suggests that the business also pays for Google.

No result does not prove that they never advertise. Try the company name as well.

## 4. Keep a small table

| website | Ad on Meta now | Ad on Google lately | One thing I noticed in the ad | Date I looked |
|---|---|---|---|---|
| | | | | |

The fourth column is your first sentence when you write to them. If you cannot find 30 businesses, choose a wider area or another kind of business.

## 5. See who has already started with ChatGPT ads

Skip this step for small local shops. Our record holds about 1 million websites whose home page we could read (December 2026). It leans toward better-known websites, so most small shops are not in it. It helps when your list is online stores, software companies, travel or other larger websites.

Save your table as `prospects.csv`. In Excel, choose the type *CSV UTF-8*. Keep the first column name exactly as `website`, in small letters. Set up the client as in the [README](README.md#start-in-3-steps), and run:

```bash
python client.py check --file prospects.csv --column website --out result.csv
```

Thirty websites use 3 of the 20 free requests a month.

| In `result.csv` | What it can mean for you |
|---|---|
| `chatgptAds` is `not_seen`, and `otherAds` has names | They have tags of other ad networks, and we saw no ChatGPT ads tag on the home page. A good first group to ask |
| `chatgptAds` is `seen` | They are set up already. Offer a review, not a start |
| `chatgptAds` is `gone` | The tag was there before and is missing now. Ask what happened |
| `chatgptAds` is `not_covered` | We have no reading of this website. It does not mean "no ads" |

A missing tag is not proof. It can be on another page, load only after cookie consent, or the company may run ads without it. So ask, do not claim: "Have you tried ChatGPT ads yet?"

## 6. Write to one business at a time

- Say what you saw, where and on which day.
- Say one thing you would test, and what it would cost them.
- Do not promise results. In one group of 30 large brands, about half struggled to earn back what they spent, and about a quarter matched or beat Google Ads ([Search Engine Journal](https://www.searchenginejournal.com/chatgpt-ads-are-growing-fast-but-are-advertisers-seeing-results/598052/), November 2026).
- Check the rules for business email in their country before you send anything, and stop when someone says no.

## Next step

Do steps 1 to 4 today. If your list is larger websites, [get a free key](https://rapidapi.com/japanaitools/api/ai-chat-ads-data-companies-leads-and-checker/pricing) for step 5. You need a paid plan only when you check more than 200 websites a month or want long lists.

We made the API and this page. Independent work, not affiliated with, endorsed by or sponsored by OpenAI, Meta, Google or any other company named here.
