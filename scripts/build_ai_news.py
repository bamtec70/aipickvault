#!/usr/bin/env python3
"""Build the AI News hub (/ai-news/) from scripts/ai_news.json.

Add a future story by inserting one object at the top of that JSON file
(newest first is also enforced by date), then run:
  python3 scripts/build_ai_news.py
"""
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_local_ai import DISC, ROOT, foot, head
from kofi import KOFI_BLOCK

DATA = Path(__file__).resolve().parent / "ai_news.json"
URL = "https://aipickvault.com/ai-news/"
TITLE = "AI News in Plain English | AI Pick Vault"
DESC = (
    "Plain-English AI news for regular people: what happened, what it means "
    "for you, and a clear link to each story. Newest stories are listed first."
)


def stories():
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    return sorted(rows, key=lambda s: s["date"], reverse=True)


def story_html(rows):
    items = []
    for s in rows:
        items.append(
            "<li>"
            f'<p class="kicker">{html.escape(s["date_label"])}</p>'
            f'<h3><a href="{html.escape(s["url"])}">{html.escape(s["title"])}</a></h3>'
            f'<p>{html.escape(s["summary"])}</p>'
            f'<p><a href="{html.escape(s["url"])}">Read the story &rarr;</a></p>'
            "</li>"
        )
    return '<ol class="news-list">' + "".join(items) + "</ol>"


def build():
    rows = stories()
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://aipickvault.com/"},
            {"@type": "ListItem", "position": 2, "name": "AI News", "item": URL},
        ],
    }
    collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "AI News in Plain English",
        "description": DESC,
        "url": URL,
        "isPartOf": {"@type": "WebSite", "name": "AI Pick Vault", "url": "https://aipickvault.com/"},
        "mainEntity": {
            "@type": "ItemList",
            "itemListOrder": "https://schema.org/ItemListOrderDescending",
            "numberOfItems": len(rows),
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i + 1,
                    "url": "https://aipickvault.com" + s["url"],
                    "name": s["title"],
                }
                for i, s in enumerate(rows)
            ],
        },
    }
    ld = "\n".join(
        f'<script type="application/ld+json">{json.dumps(o)}</script>' for o in (crumbs, collection)
    )
    hd = head(TITLE, DESC, URL, ld).replace(
        'property="og:type" content="article"', 'property="og:type" content="website"'
    ).replace('<a href="/local-ai/" class="on">', '<a href="/local-ai/">').replace(
        '<a href="/ai-news/">AI News</a>', '<a href="/ai-news/" class="on">AI News</a>'
    )
    body = f"""<section class="hero"><div class="wrap"><p class="kicker"><a href="/">Home</a> &middot; AI News</p>
<h1>AI news in plain English</h1>
<p class="lead">Short notes on AI stories that regular people may actually run into. What happened, and what it means for you.</p>
<p class="meta">Newest stories first. Written in plain words. No hype.</p></div></section>
<main class="wrap"><article class="beginner">
<div class="calm"><p><strong>What this page is:</strong> AI news can sound like a pile of product names. These notes slow that down. Each story says what happened, why a regular person might care, and where to read more or try the thing yourself. You do not need to buy anything to use this page.</p></div>
<h2>Latest stories</h2>
{story_html(rows)}
{DISC}
</article></main>
"""
    out = ROOT / "ai-news" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    # foot() adds the Ko-fi block. Keep a graphics-card sticky like other guide pages.
    out.write_text(hd + body + foot("Top pick: RTX 3060 12GB", "RTX 3060 12GB graphics card"), encoding="utf-8")
    # KOFI_BLOCK is included by foot(); imported so a missing include fails loudly if foot changes.
    if KOFI_BLOCK.split("<", 1)[0] and "ko-fi.com/bamtx" not in out.read_text(encoding="utf-8"):
        raise SystemExit("AI News hub is missing the Ko-fi link")
    print(f"wrote {out.relative_to(ROOT)} ({len(rows)} stories)")


if __name__ == "__main__":
    build()
