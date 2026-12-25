import json, os, urllib.request
from html import escape
USER = "rusiru61"
Q = """query($u:String!){user(login:$u){followers{totalCount}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
  totalCount nodes{name description stargazerCount languages(first:10){edges{size node{name color}}}}}}}"""

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": Q, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    return json.load(urllib.request.urlopen(req))["data"]["user"]

def text(x, y, s, size=14, color="#e8e6f0", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{escape(str(s))}</text>'

def save(name, h, title, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}" '
        'font-family="Segoe UI,Helvetica,Arial,sans-serif">'
        '<style>.b{animation:up 1s ease-out both;transform-box:fill-box;transform-origin:bottom}'
        '@keyframes up{from{transform:scaleY(0)}}</style>'
        f'<rect width="840" height="{h}" rx="6" fill="#17152b"/><rect width="6" height="{h}" fill="#ffb454"/>'
        + text(30, 36, title, 19, extra='font-weight="700"') + body + '</svg>')
    os.makedirs("assets", exist_ok=True)
    open(f"assets/{name}.svg", "w", encoding="utf-8").write(svg)

def build(u):
    cal = u["contributionsCollection"]["contributionCalendar"]
    repos = u["repositories"]["nodes"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    top = max(weeks + [1])
    bars = "".join(f'<rect class="b" style="animation-delay:{i*.02:.2f}s" x="{30+i*14.7:.1f}" '
        f'y="{170-max(2,n/top*100):.1f}" width="10" height="{max(2,n/top*100):.1f}" fill="{"#ff7a70" if n==top else "#ffb454"}"/>'
        for i, n in enumerate(weeks))
    save("activity", 195, f'{cal["totalContributions"]:,} contributions in the last year', bars)

    stats = [("Public repos", u["repositories"]["totalCount"]), ("Followers", u["followers"]["totalCount"]),
             ("Stars earned", sum(r["stargazerCount"] for r in repos)), ("Active weeks", sum(n > 0 for n in weeks))]
    save("numbers", 140, "By the numbers", "".join(
        text(30+i*200, 95, v, 38, "#ffb454", 'font-weight="700"') + text(30+i*200, 118, k, 13, "#a9a5c0")
        for i, (k, v) in enumerate(stats)))

    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            size, color = langs.get(n, (0, e["node"]["color"] or "#888888"))
            langs[n] = (size + e["size"], color)
    best = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for _, v in best) or 1
    body, x = "", 30.0
    for i, (n, (size, color)) in enumerate(best):
        w = size / total * 780
        body += f'<rect x="{x:.1f}" y="58" width="{w:.1f}" height="18" fill="{color}"/>'
        x += w
        lx, ly = 30 + (i % 3) * 260, 108 + (i // 3) * 26
        body += f'<circle cx="{lx+5}" cy="{ly-5}" r="5" fill="{color}"/>' + text(lx+18, ly, f"{n}  {size/total:.0%}")
    save("languages", 160, "Languages I write", body)

    picks = [r for r in repos if r["name"] != USER][:4]
    body = ""
    for i, r in enumerate(picks):
        y = 80 + i * 52
        d = r["description"] or "No description yet"
        body += text(30, y, r["name"], 16, "#ffb454", 'font-weight="700"') + text(30, y+20, d[:95] + ("…" if len(d) > 95 else ""), 13, "#a9a5c0")
    save("projects", 70 + max(1, len(picks)) * 52, "Recent projects", body)

if __name__ == "__main__":
    build(fetch())
