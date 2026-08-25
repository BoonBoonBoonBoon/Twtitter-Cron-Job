#!/usr/bin/env python3
"""Triage an Apify tweet-scraper dataset into a shortlist for the daily post-idea brief.

    python triage_tweets.py --input dataset.json --config x-sweep-queries.json \
        --out shortlist.md [--top 40] [--min-chars 60]

Reads the raw dataset (a JSON array, or JSONL), tolerates the field-name
differences between actors, dedupes, drops retweets and stubs, scores each
tweet, and writes a markdown shortlist grouped by query group.

Scoring is deliberately NOT pure engagement. The two highest-value groups
(deliverability distress, first-person reversals) are inherently low-engagement,
so group weight and first-person-admission phrasing dominate, with engagement
only log-scaled on top.

Nothing here verifies anything. Every row still has to pass the verification
gate in x-sweep-queries.json before it can enter a brief.
"""

import argparse
import json
import math
import re
import sys
from datetime import datetime, timezone

# Field aliases, in priority order. Actors disagree on all of these.
ALIASES = {
    "url": ["url", "twitterUrl", "tweetUrl", "link"],
    "id": ["id", "id_str", "tweetId", "rest_id"],
    "text": ["text", "full_text", "fullText", "content", "rawContent"],
    "created": ["createdAt", "created_at", "date", "timestamp", "publishedAt"],
    "likes": ["likeCount", "favoriteCount", "favorite_count", "likes"],
    "replies": ["replyCount", "reply_count", "replies"],
    "reposts": ["retweetCount", "retweet_count", "reposts"],
    "views": ["viewCount", "view_count", "views", "impressions"],
    "is_repost": ["isRetweet", "retweeted", "isRepost"],
    "term": ["searchTerm", "search_term", "query", "keyword"],
}

AUTHOR_KEYS = ["author", "user", "account"]
HANDLE_ALIASES = ["userName", "username", "screen_name", "screenName", "handle"]
NAME_ALIASES = ["name", "displayName", "fullName"]
FOLLOWER_ALIASES = ["followers", "followersCount", "followers_count"]

# First-person admission — the shape that makes a reversal postable.
ADMISSION = re.compile(
    r"\b(we|i|our team)\s+(just\s+)?"
    r"(killed|scrapped|shut|turned|switched|cancell?ed|dropped|ripped|fired|"
    r"replaced|stopped|abandoned|reverted|went back|hired back|rehired)\b",
    re.I,
)
# Someone reporting a bounce or a limit hitting them, in the wild.
DISTRESS = re.compile(
    r"(5\.7\.23[23]|5\.7\.515|\bTERRL\b|external recipient rate limit|"
    r"spam rate|postmaster)", re.I,
)
# Cheap promo / thread-bait that looks like signal and is not.
NOISE = re.compile(
    r"(link in bio|dm me|comment ['\"]?\w+['\"]? (and|to) i'?ll send|"
    r"here'?s the (thread|playbook)|\bfree (guide|template|checklist)\b|"
    r"drop a ['\"]?\+?1['\"]?|follow me for)", re.I,
)


def pick(obj, keys, default=None):
    for k in keys:
        if isinstance(obj, dict) and obj.get(k) not in (None, ""):
            return obj[k]
    return default


def author_of(row):
    for ak in AUTHOR_KEYS:
        sub = row.get(ak)
        if isinstance(sub, dict):
            return (
                pick(sub, HANDLE_ALIASES, ""),
                pick(sub, NAME_ALIASES, ""),
                pick(sub, FOLLOWER_ALIASES, 0) or 0,
            )
    return (
        pick(row, ["authorUsername", "username", "userName"], ""),
        pick(row, ["authorName", "name"], ""),
        pick(row, FOLLOWER_ALIASES, 0) or 0,
    )


def as_int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def parse_date(v):
    if not v:
        return None
    if isinstance(v, (int, float)):
        try:
            return datetime.fromtimestamp(v / (1000 if v > 1e11 else 1), timezone.utc)
        except (ValueError, OSError, OverflowError):
            return None
    s = str(v).strip().replace("Z", "+00:00")
    for fmt in (None, "%a %b %d %H:%M:%S %z %Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            d = datetime.fromisoformat(s) if fmt is None else datetime.strptime(str(v), fmt)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except (ValueError, TypeError):
            continue
    return None


def load(path):
    raw = open(path, encoding="utf-8").read().strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
        return data if isinstance(data, list) else [data]
    except json.JSONDecodeError:
        rows = []
        for line in raw.splitlines():
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
        return rows


def group_for(term, groups):
    """Map a tweet's originating search term back to its config group."""
    if not term:
        return None
    for g in groups:
        for q in g.get("queries", []):
            if q.strip() == str(term).strip():
                return g
    # Fall back to loose matching on the distinctive first quoted phrase.
    for g in groups:
        for q in g.get("queries", []):
            frag = re.findall(r'"([^"]{4,})"', q)
            if frag and frag[0].lower() in str(term).lower():
                return g
    return None


def normalise(row, groups):
    text = str(pick(row, ALIASES["text"], "") or "")
    handle, name, followers = author_of(row)
    url = pick(row, ALIASES["url"])
    tid = str(pick(row, ALIASES["id"], "") or "")
    if not url and handle and tid:
        url = f"https://x.com/{handle}/status/{tid}"
    term = pick(row, ALIASES["term"], "")
    grp = group_for(term, groups)
    return {
        "id": tid or url or text[:80],
        "url": url or "",
        "text": " ".join(text.split()),
        "handle": handle,
        "name": name,
        "followers": as_int(followers),
        "date": parse_date(pick(row, ALIASES["created"])),
        "likes": as_int(pick(row, ALIASES["likes"], 0)),
        "replies": as_int(pick(row, ALIASES["replies"], 0)),
        "reposts": as_int(pick(row, ALIASES["reposts"], 0)),
        "views": as_int(pick(row, ALIASES["views"], 0)),
        "is_repost": bool(pick(row, ALIASES["is_repost"], False)),
        "term": term,
        "group_id": grp["id"] if grp else "?",
        "group_name": grp["name"] if grp else "unmatched",
        "group_weight": grp.get("weight", 2) if grp else 2,
    }


def score(t):
    s = float(t["group_weight"]) * 10
    if ADMISSION.search(t["text"]):
        s += 25
    if DISTRESS.search(t["text"]):
        s += 20
    if NOISE.search(t["text"]):
        s -= 30
    engagement = t["likes"] + 2 * t["replies"] + t["reposts"]
    s += 6 * math.log1p(engagement)
    # A reply with discussion under it is often the honest take.
    if t["replies"] > t["likes"] and t["replies"] >= 3:
        s += 5
    # Very large accounts skew to commentary rather than lived experience.
    if t["followers"] > 100_000:
        s -= 5
    return round(s, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Apify dataset JSON or JSONL")
    ap.add_argument("--config", required=True, help="x-sweep-queries.json")
    ap.add_argument("--out", default="shortlist.md")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--min-chars", type=int, default=60)
    args = ap.parse_args()

    cfg = json.load(open(args.config, encoding="utf-8"))
    groups = cfg.get("groups", [])
    rows = load(args.input)
    if not rows:
        print(f"No rows read from {args.input}", file=sys.stderr)
        return 1

    seen, kept = set(), []
    dropped = {"duplicate": 0, "repost": 0, "stub": 0, "no_url": 0}
    for r in rows:
        t = normalise(r, groups)
        if t["is_repost"]:
            dropped["repost"] += 1
            continue
        if len(t["text"]) < args.min_chars:
            dropped["stub"] += 1
            continue
        if not t["url"]:
            dropped["no_url"] += 1
            continue
        key = t["url"].split("?")[0].lower()
        if key in seen:
            dropped["duplicate"] += 1
            continue
        seen.add(key)
        t["score"] = score(t)
        kept.append(t)

    kept.sort(key=lambda x: x["score"], reverse=True)
    shortlist = kept[: args.top]

    by_group = {}
    for t in shortlist:
        by_group.setdefault((t["group_id"], t["group_name"]), []).append(t)

    now = datetime.now(timezone.utc)
    out = [
        "# X sweep shortlist",
        "",
        f"Generated {now:%Y-%m-%d %H:%M} UTC from `{args.input}`.",
        "",
        f"**{len(rows)} rows in, {len(kept)} kept, {len(shortlist)} shortlisted.** "
        f"Dropped: {dropped['duplicate']} duplicates, {dropped['repost']} reposts, "
        f"{dropped['stub']} stubs under {args.min_chars} chars, {dropped['no_url']} with no URL.",
        "",
        "> Every row below is a **lead, not a source**. Open the URL, confirm the handle and date, "
        "check the account is not parody or an engagement farm, and corroborate any factual claim "
        "before it enters a brief. A tweet can be the hook; it cannot be the evidence.",
        "",
    ]

    for (gid, gname), items in sorted(by_group.items()):
        out += [f"## Group {gid} — {gname}", ""]
        for t in items:
            when = f"{t['date']:%Y-%m-%d}" if t["date"] else "date unknown"
            age = ""
            if t["date"]:
                days = (now - t["date"]).days
                age = " · last 24h" if days < 1 else f" · {days}d old"
            flags = []
            if ADMISSION.search(t["text"]):
                flags.append("first-person admission")
            if DISTRESS.search(t["text"]):
                flags.append("distress signal")
            if NOISE.search(t["text"]):
                flags.append("possible promo — check")
            out += [
                f"### @{t['handle'] or 'unknown'} — {when}{age} — score {t['score']}",
                "",
                f"> {t['text'][:600]}",
                "",
                f"- {t['url']}",
                f"- {t['likes']} likes · {t['replies']} replies · {t['reposts']} reposts"
                + (f" · {t['followers']:,} followers" if t["followers"] else ""),
                f"- Matched: `{t['term']}`" if t["term"] else "- Matched: unknown query",
            ]
            if flags:
                out.append(f"- Flags: {', '.join(flags)}")
            out += ["- [ ] Opened and verified", ""]

    open(args.out, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"{len(rows)} in → {len(kept)} kept → {len(shortlist)} shortlisted → {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
