# Task prompt edits

Three edits to the scheduled task "Daily post ideas — outbound / AI SDR". Two add the X sweep; the third is a resilience fix earned by the 25 August run.

Replace `OWNER/REPO` with the real repository path before pasting.

---

## Edit 1 — new step, inserted between step 0 (ledger) and step 1 (sweep)

> **0.5. Get the X sweep config.**
>
> Clone `https://github.com/OWNER/REPO` into the working directory. It holds `config/x-sweep-queries.json` (the queries), `config/triage_tweets.py` (the triage script) and `config/x-sweep-runbook.md` (how both work). Read the runbook before running anything.
>
> Check whether Apify tools are attached to this session. If they are not, say so in one line at the end of the run and carry on with the remaining beats — do not retry, and do not attempt the Apify HTTP API, which is blocked by the network allowlist. If the clone fails, say that in one line too and carry on.

---

## Edit 2 — replaces the "X/Twitter discourse" bullet in step 1

The current bullet reads:

> - **X/Twitter discourse.** Search for the claim rather than the platform ("VC cold pitches AI generated", "cold email doesn't work"). Threads picked up by a newsletter or news site are easier to retrieve and easier to verify.

Replace it with:

> - **X/Twitter discourse — run this beat first.** It is the only source that surfaces things before a publisher writes them up. Run the queries in `config/x-sweep-queries.json` through the Apify tweet scraper, then pipe the dataset through the triage script:
>
>   ```
>   python config/triage_tweets.py --input <dataset.json> --config config/x-sweep-queries.json --out shortlist.md
>   ```
>
>   Then open and verify the top candidates. **A scraped tweet is a lead, not a source.** It can be the hook — someone said this, here is where — but never the evidence — this is true. Before any tweet enters the brief: open the live URL, confirm the handle and date against the live post, check the account is not parody or an engagement farm, and corroborate any factual claim against trade press or a primary source. Numbers inside tweets are unsourced by default; attribute them to the person as a claim, or cut them. Never quote a tweet you could not open. Deleted, protected or suspended means drop it, not paraphrase it.
>
>   Group A of the config searches Microsoft bounce codes (`5.7.233`, `5.7.232`, TERRL). The tenant-age rollout begins mid-September 2026. If operators start hitting those limits they will post the bounce code before any publisher covers it — treat a hit there as the strongest possible lead.
>
>   Report how many tweets were scraped, how many survived triage, and how many were verified. Report the verification failures as prominently as the successes.

---

## Edit 3 — replaces item 3 in step 6 (Output)

The current item says to append to `entries` and republish to the same URL. Add the failure path. Replace with:

> 3. **Update the ledger.** Append one object per idea to `entries` in the `ledger-data` JSON block — `{"date": "YYYY-MM-DD", "angle": "...", "hook": "...", "publisher": "...", "source": "https://..."}` — with the angle in a few words and `hook` describing the shape of the hook, not the hook itself. Never delete a past entry; the 30-day window is computed from dates. Remove any backlog item you used, and add anything good the sweep turned up that didn't make the cut. Republish to the same URL by passing it as `url` to the Artifact tool. Do not create a second ledger.
>
>    **If the ledger could not be read at step 0, do not republish it.** Publishing without reading first would delete every past entry. Instead put the append-ready JSON at the end of the brief, under a heading saying it still needs applying, and note in the run summary that the 30-day spent list could not be checked — so any idea in the brief might collide with something already posted. In that case include one extra reserve idea, clearly labelled as a substitute rather than a fourth pick.

---

## Why edit 3 exists

On 25 August the ledger artifact was unreachable — the environment's network allowlist blocks `*.frame.claudeusercontent.com`. The run improvised: it refused to republish, and emitted append-ready JSON instead. That was the right call, but a future run under the same conditions might improvise differently and republish an empty ledger, destroying the entire history. Making it an instruction removes the guess.
