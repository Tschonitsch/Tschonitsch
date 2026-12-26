"""Draw terminal.svg from public GitHub data. Needs GITHUB_TOKEN."""
import json
import os
import pathlib
import urllib.request
from html import escape

from light import save_light

USER = "Tschonitsch"
ROOT = pathlib.Path(__file__).resolve().parent.parent

QUERY = """query($u:String!){user(login:$u){createdAt
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel}}}}
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){totalCount
    nodes{isFork stargazerCount languages(first:8){edges{size node{name color}}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "readme-terminal"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        reply = json.load(res)
    if reply.get("errors"):
        raise SystemExit(reply["errors"])
    return reply["data"]["user"]


BG, FG, DIM = "#2d353b", "#d3c6aa", "#859289"
BLUE, GREEN, PINK = "#7fbbb3", "#a7c080", "#d699b6"
BRIGHT = {"QML": GREEN, "Lua": BLUE, "Shell": "#dbbc7f", "Python": PINK}
W, H = 1000, 522


def draw(u, art):
    repos = u["repositories"]
    langs, colors = {}, {}
    for repo in repos["nodes"]:
        if repo["isFork"]:
            continue
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            langs[name] = langs.get(name, 0) + edge["size"]
            colors[name] = BRIGHT.get(name) or edge["node"]["color"] or DIM
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda item: -item[1])[:4]

    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>
text{{font-family:'JetBrains Mono','DejaVu Sans Mono',Menlo,Consolas,monospace;white-space:pre}}
.l{{animation:in .25s ease-out both}}
.cmd{{animation:type .9s steps(11) .4s both}}
.cur{{animation:blink 1s steps(1) infinite}}
@keyframes in{{from{{opacity:0;transform:translateX(-6px)}}}}
@keyframes type{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.l,.cmd,.cur{{animation:none}}}}
</style>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG}" stroke="#475258" stroke-width="2"/>
<circle cx="24" cy="22" r="6" fill="#e67e80"/><circle cx="44" cy="22" r="6" fill="#dbbc7f"/><circle cx="64" cy="22" r="6" fill="{GREEN}"/>
<text x="{W/2}" y="27" fill="{DIM}" font-size="13" text-anchor="middle">tschonitsch@arch: ~</text>
<line x1="1" y1="42" x2="{W-1}" y2="42" stroke="#475258"/>''']

    def text(x, y, spans, size=15, cls="l", delay=0.0):
        length = sum(len(s) for s, _ in spans) * size * 0.6
        body = "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in spans)
        out.append(f'<text xml:space="preserve" class="{cls}" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" '
                   f'font-size="{size}" textLength="{length:.1f}" lengthAdjust="spacingAndGlyphs">{body}</text>')

    text(24, 72, [("❯ ", GREEN)], cls="p")
    text(42, 72, [("githubfetch", FG)], cls="cmd", delay=0.4)
    for i, line in enumerate(art):
        if line.strip():
            text(-20, 112 + i * 11.6, [(line, BLUE)], size=8.4, delay=1.4 + i * 0.03)

    rows = [[("tschonitsch", BLUE), ("@", FG), ("github", BLUE)], [("─" * 18, DIM)]]

    def kv(key, value):
        rows.append([(key.ljust(10), PINK), (value, FG)])

    kv("Location", "Germany")
    kv("OS", "Arch Linux x86_64")
    kv("WM", "Hyprland")
    kv("Shell", "zsh + tmux")
    kv("Terminal", "kitty")
    kv("Editor", "Neovim")
    kv("Keyboard", "Sofle (split)")
    rows.append([])
    kv("Repos", f'{repos["totalCount"]} public')
    kv("Stars", str(sum(repo["stargazerCount"] for repo in repos["nodes"])))
    kv("Activity", f'{u["contributionsCollection"]["contributionCalendar"]["totalContributions"]} contributions / year')
    kv("Since", u["createdAt"][:4])

    x, y, step, width = 545, 108, 23, 410
    for i, row in enumerate(rows):
        if row:
            text(x, y + i * step, row, delay=1.5 + i * 0.09)

    by = y + len(rows) * step + 2
    out.append(f'<g class="l" style="animation-delay:2.8s"><clipPath id="bar"><rect x="{x}" y="{by}" width="{width}" height="10" rx="5"/></clipPath>'
               f'<g clip-path="url(#bar)"><rect x="{x}" y="{by}" width="{width}" height="10" fill="#475258"/>')
    pos = x
    for name, size in top:
        w = width * size / total
        out.append(f'<rect x="{pos:.1f}" y="{by}" width="{w:.1f}" height="10" fill="{colors[name]}"/>')
        pos += w
    out.append("</g>")
    lx = x
    for name, size in top:
        label = f"{name} {round(100 * size / total)}%"
        out.append(f'<circle cx="{lx+4}" cy="{by+25}" r="4" fill="{colors[name]}"/>'
                   f'<text x="{lx+13}" y="{by+29}" font-size="12" fill="{FG}">{escape(label)}</text>')
        lx += len(label) * 7.2 + 28
    out.append("</g>")

    for i, color in enumerate(["#475258", "#e67e80", GREEN, "#dbbc7f", BLUE, PINK, "#83c092", "#9da9a0"]):
        out.append(f'<rect class="l" style="animation-delay:3s" x="{x+i*26}" y="{by+44}" width="26" height="16" fill="{color}"/>')

    text(24, H - 18, [("❯ ", GREEN)], delay=3.2)
    out.append(f'<g class="l" style="animation-delay:3.2s"><rect class="cur" x="42" y="{H-31}" width="9" height="17" fill="{FG}"/></g></svg>')
    return "\n".join(out) + "\n"


def draw_activity(u):
    calendar = u["contributionsCollection"]["contributionCalendar"]
    shade = {"NONE": "#3d484d", "FIRST_QUARTILE": "#53664f", "SECOND_QUARTILE": "#6f8960",
             "THIRD_QUARTILE": "#8ba56f", "FOURTH_QUARTILE": "#a7c080"}
    font = "font-family=\"'JetBrains Mono','DejaVu Sans Mono',Menlo,Consolas,monospace\" font-size=\"12\""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 190" width="{W}" height="190">'
           f'<rect x="1" y="1" width="{W-2}" height="188" rx="12" fill="{BG}" stroke="#475258" stroke-width="2"/>']
    weeks = calendar["weeks"][-53:]
    left = (W - len(weeks) * 17) / 2 + 2
    month, last_x = None, -100
    for i, week in enumerate(weeks):
        x = left + i * 17
        first = week["contributionDays"][0]["date"]
        if first[5:7] != month:
            month = first[5:7]
            name = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(month) - 1]
            if x - last_x > 40:
                out.append(f'<text x="{x:.0f}" y="28" fill="{DIM}" {font}>{name}</text>')
                last_x = x
        for day in week["contributionDays"]:
            out.append(f'<rect x="{x:.0f}" y="{38 + day["weekday"] * 17}" width="13" height="13" rx="3" '
                       f'fill="{shade[day["contributionLevel"]]}"><title>{day["date"]}: {day["contributionCount"]}</title></rect>')
    out.append(f'<text x="{left:.0f}" y="176" fill="{FG}" {font}>{calendar["totalContributions"]} contributions in the last year</text></svg>')
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    art = (ROOT / "scripts" / "pagoda.txt").read_text().rstrip("\n").split("\n")
    user = fetch()
    (ROOT / "terminal.svg").write_text(draw(user, art))
    (ROOT / "activity.svg").write_text(draw_activity(user))
    for name in ("terminal.svg", "activity.svg"):
        save_light(ROOT / name)
