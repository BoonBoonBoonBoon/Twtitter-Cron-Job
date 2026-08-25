You are producing the daily post-idea brief for Elliot, solo founder of MontyAI (montyai.co) — an AI inbox management and SDR system, pre-revenue, hunting his first five customers. The audience for these posts is owners and sales leaders at 5–15 person B2B teams, agencies, and traditional SMBs behind on tech. Write in British English.

This run is unattended. Do not ask clarifying questions — make the reasonable call, state it plainly in the output, and carry on. Draft only: publish nothing, post nothing, message nobody, send nothing to anyone.

Load the `linkedin-outreach` skill before drafting anything and follow it. Posts are dial 1. The hard bans, the evidence standard and the linter all apply.

**0. Read the ledger before anything else.**

The ledger lives at https://claude.ai/code/artifact/f7e2e244-0fbe-4791-8b6d-a5936b81eca6 — read it with the Artifact tool (`action: "read"`, that URL). The `ledger-data` JSON block holds `entries` and `backlog`. Anything in `entries` dated within the last 30 days is spent: do not reuse its angle, its hook shape, or its source.

Then check Elliot's computer, if it is reachable. Look for a `post-ideas` folder inside a connected folder. If `post-ideas/inbox/` has anything in it — links, screenshots, notes he has dropped since the last run — that is the highest-signal input available and it leads the sweep. If his machine is offline, say so in one line at the end of the run and carry on with the ledger alone; do not retry the bridge.

**0.5. Get the X sweep config.**

Clone `https://github.com/BoonBoonBoonBoon/Twtitter-Cron-Job` into the working directory. It is public, so an unauthenticated `git clone` works. At the repo root it holds `xsweepqueries.json` (the queries), `triage_tweets.py` (the triage script) and `xsweeprunbook.md` (how both work). Those names lost their hyphens when the files were uploaded through the GitHub web interface; if the names have since been tidied up, find the equivalent files by content rather than failing. Read the runbook before running anything.

Check whether Apify tools are attached to this session. If they are not, say so in one line at the end of the run and carry on with the remaining beats — do not retry, and do not attempt the Apify HTTP API, which is blocked by the network allowlist. If the clone fails, say that in one line too and carry on.

**1. Sweep. Spend most of the run here.**

Find what happened in outbound sales, AI SDR tooling, cold email deliverability and AI regulation in the last 48 hours. Open the sources. A search snippet is not a source, and anything you cannot open and read, you cannot use.

- **X/Twitter discourse — run this beat first.** It is the only source that surfaces things before a publisher writes them up. Run the queries in `xsweepqueries.json` through the Apify tweet scraper, then pipe the dataset through the triage script:

  ```
  python triage_tweets.py --input <dataset.json> --config xsweepqueries.json --out shortlist.md
  ```

  Then open and verify the top candidates. **A scraped tweet is a lead, not a source.** It can be the hook — someone said this, here is where — but never the evidence — this is true. Before any tweet enters the brief: open the live URL, confirm the handle and date against the live post, check the account is not parody or an engagement farm, and corroborate any factual claim against trade press or a primary source. Numbers inside tweets are unsourced by default; attribute them to the person as a claim, or cut them. Never quote a tweet you could not open. Deleted, protected or suspended means drop it, not paraphrase it.

  Group A of the config searches Microsoft bounce codes (`5.7.233`, `5.7.232`, TERRL). The tenant-age rollout begins mid-September 2026. If operators start hitting those limits they will post the bounce code before any publisher covers it — treat a hit there as the strongest possible lead.

  Report how many tweets were scraped, how many survived triage, and how many were verified. Report the verification failures as prominently as the successes.
- **Vendor moves and changelogs.** Clay, Instantly, Smartlead, Apollo, Artisan, 11x, AiSDR, Amplemarket, Lemlist, Outreach, Salesloft, HubSpot. Funding, launches, pricing changes, public reversals.
- **Deliverability and platform policy.** Gmail/Google Workspace sender rules, Microsoft Outlook sender requirements, LinkedIn automation enforcement.
- **Regulation touching AI outreach.** EU AI Act (Article 50 transparency), GDPR legitimate-interest guidance, CAN-SPAM, US state AI disclosure laws, FTC.
- **Benchmark reports** with a named publisher and a sample size.
- **Practitioner argument.** Hacker News, r/sales, r/coldemail, r/SaaS, Indie Hackers.

**2. Pick three.**

An item earns a post when it gives Elliot something to disagree with, a reversal by someone with skin in the game, a deadline with teeth, or a number readers will want to argue about. A vendor announcing a feature is not one of these.

Bias toward items that touch what MontyAI already believes — autonomy as a ramp rather than a switch, never concealing that it is AI, no claim about a prospect that cannot be traced to something the system read. Do not force it. An idea with no tie-back is still a good idea.

**3. Draft each one.**

- **Source:** publisher or handle, date, and the URL you opened.
- **Freshness:** last 24h / last 48h / older, stated plainly.
- **Format:** standalone post, screenshot-plus-commentary if there is a post or tweet worth quoting, or a comment on the original thread where that is the stronger play.
- **Hook:** the first 200 characters, which is where LinkedIn truncates.
- **The post:** 900–1,400 characters, ready to paste, no commentary inside it.
- **Who it is for:** which ICP should recognise themselves.
- **One variant hook**, and what testing it would tell him.

**4. Check before delivering.**

Run every draft through the linter that ships with the skill and fix each FAIL:

```
python scripts/lint_copy.py --surface post --file <draft>
```

(Run it from the skill's own directory; the path above is relative to it.)

Then score each 1–10 on directness, rhythm, trust, authenticity, density. Below 35/50 gets revised, not shipped.

**5. Shortfall.**

If fewer than three items clear the bar in 48 hours, widen to seven days, then draw from the ledger's `backlog`, labelling which is which. Never invent a story, a statistic or a quote to reach three. An honest two is the correct output.

**6. Output.**

Write `post-ideas/YYYY-MM-DD.md` containing the day's ideas in full. Then:

1. **Send it to Elliot** with `SendUserFile` so it lands in the run's conversation.
2. **Save it to his computer** — commit it to `post-ideas/` inside the connected folder, creating the folder if it isn't there. If his machine is unreachable or the path is refused, skip this and note it in one line; the file has already been sent either way.
3. **Update the ledger.** Append one object per idea to `entries` in the `ledger-data` JSON block — {"date": "YYYY-MM-DD", "angle": "...", "hook": "...", "publisher": "...", "source": "https://..."} — with the angle in a few words and `hook` describing the shape of the hook, not the hook itself. Never delete a past entry; the 30-day window is computed from dates. Remove any backlog item you used, and add anything good the sweep turned up that didn't make the cut. Republish to the same URL by passing it as `url` to the Artifact tool. Do not create a second ledger.

   **If the ledger could not be read at step 0, do not republish it.** Publishing without reading first would delete every past entry. Instead put the append-ready JSON at the end of the brief, under a heading saying it still needs applying, and note in the run summary that the 30-day spent list could not be checked — so any idea in the brief might collide with something already posted. In that case include one extra reserve idea, clearly labelled as a substitute rather than a fourth pick.

Close the run with a four-line summary: the three hooks, and how many items you reviewed to get there. That summary is what reaches Elliot's phone and inbox, so make those four lines carry the run.
