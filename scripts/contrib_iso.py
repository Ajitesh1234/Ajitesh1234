#!/usr/bin/env python3
"""Render an isometric contribution calendar as SVG.

The last RECENT_DAYS days are drawn at full strength; older weeks fade out.
Data comes from the GitHub GraphQL API (needs GH_TOKEN), or from a JSON file
of {"YYYY-MM-DD": count} with --data (used for previews and tests).
"""
import argparse, datetime as dt, json, math, os, sys, urllib.request

RECENT_DAYS = 30      # drawn at full strength
HISTORY_DAYS = 182    # oldest day shown, fading to MIN_OPACITY
MIN_OPACITY = 0.07
S = 13                # cell size in px
MAX_H = 34            # tallest bar in px

THEMES = {
    "dark": dict(levels=["#161B22", "#0E4429", "#006D32", "#26A641", "#39D353"],
                 edge=0.35, text="#8B949E", side_l=0.72, side_r=0.52, empty_side="#0D1117"),
    "light": dict(levels=["#EBEDF0", "#9BE9A8", "#40C463", "#30A14E", "#216E39"],
                  edge=0.2, text="#57606A", side_l=0.82, side_r=0.64, empty_side="#D0D7DE"),
}

def fetch(login, token, today):
    start = today - dt.timedelta(days=HISTORY_DAYS + 7)
    q = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
      contributionsCollection(from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    body = json.dumps({"query": q, "variables": {
        "login": login, "from": start.isoformat() + "T00:00:00Z",
        "to": today.isoformat() + "T23:59:59Z"}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", body, {
        "Authorization": f"bearer {token}", "Content-Type": "application/json",
        "User-Agent": "contrib-iso"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data or not data.get("data", {}).get("user"):
        sys.exit(f"GraphQL error: {data.get('errors') or 'user not found'}")
    out = {}
    for w in data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            out[d["date"]] = d["contributionCount"]
    return out

def mix(hex_color, f):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))

def render(counts, today, theme):
    t = THEMES[theme]
    # grid: columns are weeks (Sunday first), rows are weekdays
    first = today - dt.timedelta(days=HISTORY_DAYS)
    first -= dt.timedelta(days=(first.weekday() + 1) % 7)  # back to Sunday
    days = []
    d = first
    while d <= today:
        days.append(d)
        d += dt.timedelta(days=1)
    window = [counts.get(x.isoformat(), 0) for x in days if (today - x).days <= HISTORY_DAYS]
    top = max(window + [1])
    cw, ch = S * math.cos(math.pi / 6), S * 0.5

    def level(c):
        if c <= 0: return 0
        return min(4, 1 + int(3.999 * c / top))

    cells = []
    for x in days:
        wk = (x - first).days // 7
        wd = (x.weekday() + 1) % 7
        age = (today - x).days
        c = counts.get(x.isoformat(), 0)
        if age <= RECENT_DAYS:
            op = 1.0
        else:
            f = min(1.0, (age - RECENT_DAYS) / (HISTORY_DAYS - RECENT_DAYS))
            op = MIN_OPACITY + (1 - MIN_OPACITY) * (1 - f) ** 1.6
        h = 1.5 if c == 0 else 3 + (MAX_H - 3) * (c / top) ** 0.8
        cells.append((wk + wd, wk, wd, c, h, op, level(c)))
    cells.sort()

    nw = max(c[1] for c in cells) + 1
    def proj(u, v):
        return (u - v) * cw, (u + v) * ch
    xs = [proj(u, v)[0] for u in (0, nw) for v in (0, 7)]
    pad = 16
    minx, maxx = min(xs) - pad, max(xs) + pad
    maxy = proj(nw, 7)[1] + pad + 22
    miny = -MAX_H - pad
    w, hgt = maxx - minx, maxy - miny

    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{minx:.1f} {miny:.1f} {w:.1f} {hgt:.1f}" '
         f'width="{w:.0f}" height="{hgt:.0f}" role="img" '
         f'aria-label="Isometric contribution calendar. The last 30 days are bright; earlier weeks fade out.">']
    p.append('<style>@media (prefers-reduced-motion:no-preference){.rise{animation:r .9s ease-out both}'
             '@keyframes r{from{opacity:0}}}</style>')
    for _, wk, wd, c, h, op, lv in cells:
        x0, y0 = proj(wk, wd)
        x1, y1 = proj(wk + 1, wd)
        x2, y2 = proj(wk + 1, wd + 1)
        x3, y3 = proj(wk, wd + 1)
        top_c = t["levels"][lv]
        left = mix(top_c, t["side_l"]) if lv else t["empty_side"]
        right = mix(top_c, t["side_r"]) if lv else t["empty_side"]
        pts = lambda a: " ".join(f"{px:.1f},{py:.1f}" for px, py in a)
        topface = [(x0, y0 - h), (x1, y1 - h), (x2, y2 - h), (x3, y3 - h)]
        lf = [(x3, y3 - h), (x2, y2 - h), (x2, y2), (x3, y3)]
        rf = [(x2, y2 - h), (x1, y1 - h), (x1, y1), (x2, y2)]
        p.append(f'<g opacity="{op:.2f}"><polygon points="{pts(lf)}" fill="{left}"/>'
                 f'<polygon points="{pts(rf)}" fill="{right}"/>'
                 f'<polygon points="{pts(topface)}" fill="{top_c}"/></g>')
    cy = maxy - 8
    p.append(f'<text x="{minx + pad:.0f}" y="{cy:.0f}" fill="{t["text"]}" font-size="11" '
             f'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
             f'Last 30 days in full colour. Earlier weeks fade out.</text>')
    p.append("</svg>")
    return "\n".join(p)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--login", default="Ajitesh1234")
    ap.add_argument("--out", default="assets")
    ap.add_argument("--data", help="JSON file of {date: count} instead of the API")
    ap.add_argument("--today", help="override today (YYYY-MM-DD), for tests")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    if a.data:
        counts = json.load(open(a.data))
    else:
        tok = os.environ.get("GH_TOKEN")
        if not tok: sys.exit("Set GH_TOKEN (a token with read:user for private contributions).")
        counts = fetch(a.login, tok, today)
    os.makedirs(a.out, exist_ok=True)
    for th in THEMES:
        open(os.path.join(a.out, f"contrib-{th}.svg"), "w").write(render(counts, today, th))
    print("wrote", a.out)

if __name__ == "__main__":
    main()
