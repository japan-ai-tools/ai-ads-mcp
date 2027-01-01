# How to see if a competitor advertises on ChatGPT

There are two things you can check. They answer different questions, so use both.

| Check | What it tells you | Where it works |
|---|---|---|
| 1. OpenAI's Ads Library | Ads that were served | EEA and Brazil only |
| 2. The measurement tag on the company's website | The company is set up to measure ChatGPT ads | Any country (if the website can be checked) |

*Checked against OpenAI's own pages on 31 December 2026. Coverage can change, so check OpenAI's page for the current coverage.*

## 1. Look in OpenAI's Ads Library (EEA and Brazil)

OpenAI publishes a public [Ads Library](https://openai.com/ads-library/). OpenAI says that, at present, it covers ads served to users in the European Economic Area and Brazil. Its filters let you search by ad content, advertiser and time period.

- **You find your competitor:** you can see their ads that were served there.
- **You find nothing:** this says nothing about other countries. A company that advertises only outside the EEA and Brazil would not be expected to appear.

OpenAI runs the library. The ads in it belong to the advertisers. Its [terms of use](https://openai.com/ads-library/terms-of-use/) allow information and research use and do not allow selling or monetizing the data. This page only links to it. Nothing from the library is copied here or into our tool.

## 2. Any country: check the website for the tag

OpenAI gives advertisers a small measurement script (a "tag" or "pixel") that they can add to their website to measure their ads. A website that carries it most likely belongs to a company that is set up for ChatGPT ads.

Ways to check a competitor's website:

- **A website technology lookup tool you already use.** Some of them may report this tag. Look up the competitor's domain.
- **Our tool.** We made the tool in this repository, so read this as our own product. You give it a website. It answers `seen`, `not_seen`, `gone` or `not_covered`. For a website with the tag, it also gives the first day we saw it. Our record began on 2026-12-26, so the company may have started earlier. See the [README](README.md) for how to call it, the free plan and the limits.

## 3. What these checks cannot tell you

- **The tag is not proof that an ad is running today.** It shows that the company is set up.
- **A missing tag is not proof either.** The tag can be on a page we did not read, or load only after cookie consent. If we have no reading of a website, the answer is `not_covered`. That means "we do not know", not "no".
- **No result in the Ads Library says nothing about other countries.**
- **Neither check is a full list of advertisers.** Use them to answer a question about one company, not to count a market.

---

Independent page. Not affiliated with, endorsed by or sponsored by OpenAI.
