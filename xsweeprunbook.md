# X sweep — runbook

Three files, meant to live together in `post-ideas/config/`:

| File | What it is |
|---|---|
| `x-sweep-queries.json` | 28 queries in five groups, written as X advanced-search operator strings |
| `triage_tweets.py` | Turns a raw Apify dataset into a ranked, deduped shortlist |
| `x-sweep-runbook.md` | This file |

## Before the first run

Two things are blocking, and neither can be fixed from a scheduled session.

**1. Apify has to attach to the session.** Connectors attach when a session starts. Today's run began before you enabled it, and refreshing the tool list re-reads existing connections rather than dialling new ones. Open a fresh conversation and check the Apify tools are there.

**2. Test whether it attaches to a *scheduled* run, not just an interactive one.** Interactively-authenticated connectors sometimes do not attach to cron sessions. This matters more than it sounds: if Apify only works when you are sitting there, the daily brief cannot depend on it, and the fallback is the API route below. Easiest test is to let tomorrow's routine try it and report.

**3. If you want the API route instead**, add `api.apify.com` to environment settings → Code → Network access → Custom → Allowed domains. It is currently blocked, same as the ledger domain. Add `*.frame.claudeusercontent.com` while you are on that page.

## Running it

Pick a tweet-scraper actor and confirm its input schema before the first call — actors disagree on field names. Put the operator string into whatever the actor calls its search field rather than using actor-specific filter fields; the operators are the portable layer and they paste straight into X search for a manual spot-check.

**Run 1 — calibration. Group A only.** Eight queries, 25 results each, up to 200 results. This tells you the output shape and the real per-result cost before committing to a full sweep. Group A is the right calibration group because its queries are so specific that a junk result means the actor is misbehaving, not that the query is loose.

**Run 2 — full sweep.** All five groups, roughly 1,150 results at the caps in the config. Groups B and C get a second pass at a different engagement floor.

Then triage:

```bash
python triage_tweets.py --input dataset.json --config x-sweep-queries.json --out shortlist.md
```

Optional: `--top 40` (shortlist length), `--min-chars 60` (stub threshold).

The script reads JSON or JSONL, tolerates the field-name differences between actors, drops reposts, stubs, duplicates and rows with no URL, then scores what is left.

## How the scoring works, and why it is not engagement

The two most valuable groups are inherently low-engagement. A founder tweeting "we killed our AI SDR" to 6,000 followers gets 140 likes; a thread-bait account gets 900 for nothing. Sorting by engagement would bury the first and promote the second, which is how most social listening ends up recommending garbage.

So the score is group weight first, then two phrase classes on top:

- **First-person admission** (+25) — "we killed", "we turned off", "we went back to". This is the shape that makes a reversal postable rather than commentary about someone else's reversal.
- **Distress signal** (+20) — bounce codes, TERRL, spam-rate thresholds. Someone reporting something happening to them.
- **Promo pattern** (−30) — "link in bio", "comment X and I'll send", "free template". Flagged rather than deleted, so you can see what was demoted and disagree.

Engagement enters only log-scaled, so it breaks ties without setting the order. Replies outnumbering likes gets a small bonus — that usually means an argument, and arguments are where the postable disagreement lives. Accounts over 100k followers get a small penalty, because at that size you are reading commentary rather than lived experience.

Tune the weights in `score()` after the first real run. My numbers are a starting guess, not a finding.

## What comes out, and what it is not

A markdown shortlist grouped by query group, each row carrying the text, the URL, engagement, which query matched it, any flags, and an unticked **Opened and verified** box.

That box is the whole point. A scraped tweet is a lead, not a source. Under the skill's evidence standard it can be the **hook** — someone said this, here is where — but never the **evidence** — this is true. The difference matters most exactly where the material is best: a tweet claiming "we churned off three AI SDR vendors and all three inflated their reply rates" is a great hook and worthless as a fact until something else carries it.

Before any row enters a brief: open the live URL, confirm handle and date against the live post, check the account is not parody or an engagement farm, and for a factual claim find corroboration in trade press or a primary source. For screenshot-plus-commentary, confirm the post is still up at the moment you publish. Deleted, protected or suspended means drop it — not paraphrase it from the scrape.

Numbers inside tweets are unsourced by default. They fail the linter and they fail the brand line. Attribute to the person as a claim, or cut.

## Where this fits the daily brief

X becomes the leading beat and runs first, because it is the only source that surfaces things before a publisher writes them up. Today's sweep was blind here — nothing from X, Hacker News or Reddit was retrievable, so all three drafted ideas came from newsletters and trade press, and the strict 48-hour window came back empty for the fifth day running. That is a retrieval problem as much as a news problem.

Order once this works: X sweep → triage → verify the top few → then the existing beats (vendor moves, deliverability, regulation, practitioner argument) to corroborate and fill gaps.

Group A has a specific job worth protecting. The Microsoft TERRL rollout begins mid-September. If operators start hitting `5.7.233` on new tenants, they will tweet the bounce code before any publisher covers it — which is a same-day post with a real number in it, and the sort of thing that is only available to someone actually watching.

## Tune after run one

- Any group returning results that are all junk needs a **narrower query**, not a lower cap.
- Any group hitting its ceiling with usable material needs a **higher cap**.
- Log which queries produced shortlisted rows. After a fortnight, retire the ones that never do — the same rotation discipline the message ledger uses, for the same reason.
