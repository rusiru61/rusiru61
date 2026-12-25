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

def text(x, y, s, size=14, color="#8b949e", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{escape(str(s))}</text>'

def save(name, h, title, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}" '
        'font-family="Segoe UI,Helvetica,Arial,sans-serif">'
        '<style>.b{animation:up 1s ease-out both;transform-box:fill-box;transform-origin:bottom}'
        '@keyframes up{from{transform:scaleY(0)}}</style>'
        f'<rect x="0.5" y="0.5" width="839" height="{h-1}" rx="10" fill="none" stroke="#30363d"/>'
        + text(30, 36, title, 15, extra='font-weight="600"') + body + '</svg>')
    os.makedirs("assets", exist_ok=True)
    open(f"assets/{name}.svg", "w", encoding="utf-8").write(svg)

def header():
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="840" height="170" viewBox="0 0 840 170" text-anchor="middle" font-family="Segoe UI,Helvetica,Arial,sans-serif">'
        '<style>.n{fill:#e6edf3}@media(prefers-color-scheme:light){.n{fill:#1f2328}}</style>'
        '<text class="n" x="420" y="74" font-size="62" font-weight="800">Yashith Rusiru</text>'
        '<rect x="370" y="96" width="100" height="4" rx="2" fill="#f2cc60"/>'
        '<text x="420" y="142" font-size="24" fill="#8b949e">A developer who builds in public.</text></svg>')
    os.makedirs("assets", exist_ok=True)
    open("assets/header.svg", "w", encoding="utf-8").write(svg)

def build(u):
    header()
    cal = u["contributionsCollection"]["contributionCalendar"]
    repos = u["repositories"]["nodes"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    top = max(weeks + [1])
    bars = "".join(f'<rect class="b" style="animation-delay:{i*.02:.2f}s" x="{30+i*14.7:.1f}" '
        f'y="{170-max(2,n/top*100):.1f}" width="10" height="{max(2,n/top*100):.1f}" fill="{"#f2cc60" if n==top else "#8a7434"}"/>'
        for i, n in enumerate(weeks))
    save("activity", 195, f'{cal["totalContributions"]:,} contributions in the last year', bars)

    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            size, color = langs.get(n, (0, e["node"]["color"] or "#888888"))
            langs[n] = (size + e["size"], color)
    best = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for _, v in best) or 1
    body, x = "", 30.0
    for i, (n, (size, _)) in enumerate(best):
        color = ["#f2cc60","#c9a94f","#a0873f","#776530","#554a2a","#3a3524"][i]
        w = size / total * 780
        body += f'<rect x="{x:.1f}" y="58" width="{w:.1f}" height="18" fill="{color}"/>'
        x += w
        lx, ly = 30 + (i % 3) * 260, 108 + (i // 3) * 26
        body += f'<circle cx="{lx+5}" cy="{ly-5}" r="5" fill="{color}"/>' + text(lx+18, ly, f"{n}  {size/total:.0%}")
    save("languages", 160, "Languages", body)

if __name__ == "__main__":
    build(fetch())
