import base64
import html
import pathlib
import re
import urllib.request

FEED_URL = "https://joanescamilla.com/feed.xml"
ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = ROOT / "assets" / "onest.woff2"
OUT = ROOT / "assets" / "writing.svg"
POSTS_SHOWN = 4
GROUND, EDGE, INK, MUTED = "#15111d", "#2e2540", "#eee9f5", "#968aa8"
WIDTH, TOP, ROW = 1280, 116, 60


def latest_posts(feed):
    items = re.findall(r"<item>.*?<title>(.*?)</title>.*?<pubDate>\w+, (\d+ \w+ \d+)", feed, re.S)
    return [(html.unescape(title), date) for title, date in items[:POSTS_SHOWN]]


def render(posts):
    font = base64.b64encode(FONT.read_bytes()).decode()
    height = TOP + ROW * len(posts)
    rows = "".join(
        f'<text x="48" y="{124 + i * ROW}" font-size="17" fill="{MUTED}" class="mono">{html.escape(date)}</text>'
        f'<text x="230" y="{124 + i * ROW}" font-size="23" font-weight="500" fill="{INK}">{html.escape(title)}</text>'
        f'<line x1="48" x2="{WIDTH - 48}" y1="{146 + i * ROW}" y2="{146 + i * ROW}" stroke="{EDGE}"/>'
        for i, (title, date) in enumerate(posts))
    label = "Latest writing: " + "; ".join(title for title, _ in posts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{html.escape(label)}">'
        f"<title>{html.escape(label)}</title>"
        f"<style>@font-face{{font-family:O;src:url(data:font/woff2;base64,{font}) format('woff2');font-weight:100 900}}"
        f"text{{font-family:O,'Segoe UI',system-ui,sans-serif}}.mono{{font-family:ui-monospace,'Cascadia Code',Consolas,monospace}}</style>"
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{height - 2}" rx="14" fill="{GROUND}" stroke="{EDGE}" stroke-width="2"/>'
        f'<text x="48" y="66" font-size="30" font-weight="700" fill="{INK}">Latest writing</text>'
        f'<text x="{WIDTH - 48}" y="66" font-size="17" fill="{MUTED}" text-anchor="end">updated daily from joanescamilla.com</text>'
        f"{rows}</svg>"
    )


def main():
    request = urllib.request.Request(FEED_URL, headers={"User-Agent": "profile-readme-writing-card"})
    feed = urllib.request.urlopen(request, timeout=30).read().decode("utf-8")
    posts = latest_posts(feed)
    if not posts:
        raise SystemExit("feed has no posts")
    OUT.write_text(render(posts), encoding="utf-8")


if __name__ == "__main__":
    main()
