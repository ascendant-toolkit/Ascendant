"""Make the keyword flashcards big and put them at the top of the Tips & keywords tab.

Lesson pages build their flashcards with Lib.cards() into <div id="fc1">, normally under the tips and command words.
build.py calls apply(), which moves that block to the top of the tab and enlarges the card.
"""
import re

CSS = """<style>/* big flashcards */
.fc{max-width:none;margin-bottom:28px}
.fc .face{min-height:clamp(260px,38vh,380px);padding:32px clamp(18px,4vw,48px);font-size:clamp(1.15rem,2.4vw,1.5rem);line-height:1.5;border-radius:18px;box-shadow:0 2px 14px rgba(0,0,0,.08)}
.fc .face b{font-size:clamp(1.6rem,4vw,2.4rem);line-height:1.25}
.fc .face small{font-size:.78rem;margin-bottom:12px}
.fc .row .b{padding:11px 18px;font-size:1rem}
.fc .row .note{font-size:.95rem}
</style>
"""
BLOCK = re.compile(r'[ \t]*<h2>Keyword flashcards</h2>\s*<div id="fc1"></div>\s*')


def apply(page):
    m = BLOCK.search(page)
    tips = re.search(r'<section id="tips"[^>]*>\s*', page)
    if not m or not tips or m.start() < tips.end():
        return page
    cards = '<h2>Keyword flashcards</h2>\n  <p class="note">Click the card to flip it. Use ◀ ▶ to move through the deck.</p>\n  <div id="fc1"></div>\n  '
    page = page[:m.start()] + page[m.end():]
    page = page[:tips.end()] + cards + page[tips.end():]
    head = page.index("</head>")
    at = page.rfind("</style>", 0, head) + len("</style>")
    return page[:at] + "\n" + CSS + page[at:]
