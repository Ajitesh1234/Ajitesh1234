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


def gql(token, query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", body, {
        "Authorization": f"bearer {token}", "Content-Type": "application/json",
        "User-Agent": "contrib-iso"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data or not data.get("data", {}).get("user"):
        sys.exit(f"GraphQL error: {data.get('errors') or 'user not found'}")
    return data["data"]["user"]

def fetch_profile(login, token, exclude):
    q = """query($login:String!){user(login:$login){name login createdAt
      followers{totalCount} following{totalCount} organizations{totalCount}
      starredRepositories{totalCount} watching{totalCount}
      sponsoring{totalCount} sponsorshipsAsMaintainer{totalCount}
      contributionsCollection{totalCommitContributions totalPullRequestContributions
        totalIssueContributions totalPullRequestReviewContributions restrictedContributionsCount
        commitContributionsByRepository(maxRepositories:100){repository{nameWithOwner}}}
      repositories(ownerAffiliations:OWNER,first:100,orderBy:{field:PUSHED_AT,direction:DESC}){
        totalCount
        nodes{name isFork stargazerCount forkCount diskUsage watchers{totalCount}
          licenseInfo{spdxId} releases{totalCount}
          languages(first:12,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""
    u = gql(token, q, {"login": login})
    repos = [r for r in u["repositories"]["nodes"] if r["name"] not in exclude and not r["isFork"]]
    langs, colors, lic = {}, {}, {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            langs[n] = langs.get(n, 0) + e["size"]
            colors[n] = e["node"]["color"]
        if r["licenseInfo"] and r["licenseInfo"]["spdxId"] not in (None, "NOASSERTION"):
            lic[r["licenseInfo"]["spdxId"]] = lic.get(r["licenseInfo"]["spdxId"], 0) + 1
    c = u["contributionsCollection"]
    st = {
        "name": u["name"] or u["login"], "created": u["createdAt"][:10],
        "followers": u["followers"]["totalCount"], "following": u["following"]["totalCount"],
        "orgs": u["organizations"]["totalCount"], "starred": u["starredRepositories"]["totalCount"],
        "watching": u["watching"]["totalCount"], "sponsoring": u["sponsoring"]["totalCount"],
        "sponsors": u["sponsorshipsAsMaintainer"]["totalCount"],
        "commits": c["totalCommitContributions"] + c["restrictedContributionsCount"],
        "reviews": c["totalPullRequestReviewContributions"],
        "prs": c["totalPullRequestContributions"], "issues": c["totalIssueContributions"],
        "contributed_to": len(c["commitContributionsByRepository"]),
        "repos": len(repos), "stars": sum(r["stargazerCount"] for r in repos),
        "forks": sum(r["forkCount"] for r in repos),
        "watchers": sum(r["watchers"]["totalCount"] for r in repos),
        "releases": sum(r["releases"]["totalCount"] for r in repos),
        "disk_kb": sum(r["diskUsage"] or 0 for r in repos),
        "license": max(lic, key=lic.get) if lic else None,
        "languages": langs, "language_colors": colors,
    }
    try:  # packages need an extra token scope; leave the row out if unavailable
        pq = "query($login:String!){user(login:$login){packages(first:1){totalCount}}}"
        st["packages"] = gql(token, pq, {"login": login})["packages"]["totalCount"]
    except BaseException:
        st["packages"] = None
    return st

def years_ago(created, today):
    y = today.year - int(created[:4]) - ((today.month, today.day) < (int(created[5:7]), int(created[8:10])))
    return "less than a year ago" if y < 1 else f"{y} year{'s' if y != 1 else ''} ago"

def render_stats(st, today, theme, counts=None):
    t = THEMES[theme]
    dark = theme == "dark"
    ink = "#E6EDF3" if dark else "#1F2328"
    card = "#0D1117" if dark else "#FFFFFF"
    line = "#30363D" if dark else "#D0D7DE"
    head = t["levels"][4] if dark else t["levels"][4]
    F = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
    W = 760
    L, R = 32, 400
    def esc(x): return str(x).replace("&", "&amp;").replace("<", "&lt;")
    def block(x, y, title, items):
        out = [f'<text x="{x}" y="{y}" fill="{head}" font-size="14" font-weight="600" font-family="{F}">{title}</text>']
        k = 0
        for val, label in items:
            if val is None: continue
            yy = y + 28 + k * 23
            out.append(f'<rect x="{x}" y="{yy - 8}" width="5" height="5" rx="1.5" fill="{t["levels"][3]}"/>')
            out.append(f'<text x="{x + 15}" y="{yy}" fill="{t["text"]}" font-size="13" font-family="{F}">'
                       f'<tspan fill="{ink}" font-weight="600">{esc(val)}</tspan> {esc(label)}</text>')
            k += 1
        return out, k
    plural = lambda n, one, many: one if n == 1 else many
    p = []
    # header
    p.append(f'<text x="{L}" y="44" fill="{ink}" font-size="20" font-weight="700" font-family="{F}">{esc(st["name"])}</text>')
    p.append(f'<text x="{L}" y="66" fill="{t["text"]}" font-size="13" font-family="{F}">Joined GitHub {years_ago(st["created"], today)}</text>')
    p.append(f'<text x="{L}" y="86" fill="{t["text"]}" font-size="13" font-family="{F}">Followed by '
             f'<tspan fill="{ink}" font-weight="600">{st["followers"]}</tspan> {plural(st["followers"], "user", "users")}</text>')
    # recent 13 weeks strip, one square per week
    if counts:
        sums = []
        for wk in range(12, -1, -1):
            sums.append(sum(counts.get((today - dt.timedelta(days=wk * 7 + d)).isoformat(), 0) for d in range(7)))
        top = max(sums + [1])
        for i, v in enumerate(sums):
            lv = 0 if v == 0 else min(4, 1 + int(3.999 * v / top))
            p.append(f'<rect x="{R + i * 17}" y="34" width="13" height="13" rx="2.5" fill="{t["levels"][lv]}"/>')
    if st.get("contributed_to") is not None:
        p.append(f'<text x="{R}" y="72" fill="{t["text"]}" font-size="13" font-family="{F}">Contributed to '
                 f'<tspan fill="{ink}" font-weight="600">{st["contributed_to"]}</tspan> {plural(st["contributed_to"], "repository", "repositories")}</text>')
    y0 = 112
    a, na = block(L, y0, "Activity", [(st["commits"], "Commits"), (st["reviews"], "Pull requests reviewed"),
                  (st["prs"], "Pull requests opened"), (st["issues"], "Issues opened")])
    b, nb = block(R, y0, "Community stats", [(st["orgs"], "Member of organizations"), (st["following"], "Following"),
                  (st["sponsoring"], "Sponsoring repositories"), (st["starred"], "Starred repositories"),
                  (st["watching"], "Watching repositories")])
    p += a + b
    y1 = y0 + 28 + max(na, nb) * 23 + 14
    lic = f'Prefers {st["license"]} license' if st.get("license") else None
    disk = st.get("disk_kb", 0) / 1024
    p.append(f'<text x="{L}" y="{y1}" fill="{head}" font-size="14" font-weight="600" font-family="{F}">{st["repos"]} Repositories</text>')
    left = [(st["releases"], plural(st["releases"], "Release", "Releases")),
            (st.get("packages"), "Packages"), (f"{disk:.1f} MB", "used")]
    right = [(st["sponsors"], "Sponsors"), (st["stars"], plural(st["stars"], "Stargazer", "Stargazers")),
             (st["forks"], plural(st["forks"], "Forker", "Forkers")), (st["watchers"], plural(st["watchers"], "Watcher", "Watchers"))]
    items = []
    k = 0
    def row(x, yy, val, label, strong=True):
        return [f'<rect x="{x}" y="{yy - 8}" width="5" height="5" rx="1.5" fill="{t["levels"][3]}"/>',
                f'<text x="{x + 15}" y="{yy}" fill="{t["text"]}" font-size="13" font-family="{F}">'
                + (f'<tspan fill="{ink}" font-weight="600">{esc(val)}</tspan> ' if val != "" else "") + f'{esc(label)}</text>']
    yy = y1 + 28
    ly = []
    if lic: ly.append(("", lic))
    ly += [(v, l) for v, l in left if v is not None]
    for i, (v, l) in enumerate(ly): p += row(L, yy + i * 23, v, l)
    for i, (v, l) in enumerate(right): p += row(R, yy + i * 23, v, l)
    y2 = yy + max(len(ly), len(right)) * 23 + 14
    # languages
    langs = sorted(st["languages"].items(), key=lambda kv: -kv[1])
    total = sum(v for _, v in langs) or 1
    cols = st.get("language_colors", {})
    fallback = ["#39D353", "#26A641", "#238636", "#8B949E", "#58A6FF", "#D29922", "#F0883E", "#BC8CFF"]
    def col(i, n): return cols.get(n) or fallback[i % len(fallback)]
    p.append(f'<text x="{L}" y="{y2}" fill="{head}" font-size="14" font-weight="600" font-family="{F}">{len(langs)} Languages</text>')
    p.append(f'<text x="{W / 2}" y="{y2 + 26}" fill="{head}" font-size="12" text-anchor="middle" font-family="{F}">Most used languages</text>')
    shown = langs[:8]
    x = float(L); bw = W - 2 * L
    p.append(f'<clipPath id="bar"><rect x="{L}" y="{y2 + 36}" width="{bw}" height="9" rx="4.5"/></clipPath><g clip-path="url(#bar)">')
    for i, (n, v) in enumerate(langs):
        w = bw * v / total
        p.append(f'<rect x="{x:.1f}" y="{y2 + 36}" width="{w + 0.5:.1f}" height="9" fill="{col(i, n)}"/>')
        x += w
    p.append("</g>")
    lx, ry = float(L), y2 + 66
    for i, (n, v) in enumerate(shown):
        label = esc(n)
        wlab = 18 + len(label) * 6.6 + 22
        if lx + wlab > W - L:
            lx = float(L); ry += 22
        p.append(f'<circle cx="{lx + 5:.1f}" cy="{ry - 4}" r="5" fill="{col(i, n)}"/>')
        p.append(f'<text x="{lx + 16:.1f}" y="{ry}" fill="{t["text"]}" font-size="12" font-family="{F}">{label}</text>')
        lx += wlab
    H = ry + 24
    head_svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
                f'aria-label="GitHub analytics: activity, community, repositories and most used languages">',
                f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{card}" stroke="{line}"/>']
    return "\n".join(head_svg + p + ["</svg>"])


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
    ap.add_argument("--stats-data", help="JSON file of profile stats instead of the API (previews)")
    ap.add_argument("--exclude-repos", default="", help="comma-separated repo names to leave out of totals")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    if a.data:
        counts = json.load(open(a.data))
    else:
        tok = os.environ.get("GH_TOKEN")
        if not tok: sys.exit("Set GH_TOKEN (a token with read:user for private contributions).")
        counts = fetch(a.login, tok, today)
    if a.stats_data:
        stats = json.load(open(a.stats_data))
    else:
        stats = fetch_profile(a.login, os.environ["GH_TOKEN"], set(filter(None, a.exclude_repos.split(","))))
    os.makedirs(a.out, exist_ok=True)
    for th in THEMES:
        open(os.path.join(a.out, f"stats-{th}.svg"), "w").write(render_stats(stats, today, th, counts))
    for th in THEMES:
        open(os.path.join(a.out, f"contrib-{th}.svg"), "w").write(render(counts, today, th))
    print("wrote", a.out)

if __name__ == "__main__":
    main()
