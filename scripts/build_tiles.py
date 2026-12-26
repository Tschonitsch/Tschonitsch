"""Draw the link tiles and write README.md. Edit the lists below."""
import pathlib
import re
from html import escape

from light import save_light
root = pathlib.Path(__file__).resolve().parent.parent
chips = root/"chips"; chips.mkdir(exist_ok=True)
FONT = "font-family=\"'JetBrains Mono','DejaVu Sans Mono',Menlo,Consolas,monospace\""
BG, FG = "#2d353b", "#d3c6aa"
BLUE, GREEN, PINK, YELLOW = "#7fbbb3", "#a7c080", "#d699b6", "#dbbc7f"

def text(x, y, s, color, size=14, weight="normal"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" {FONT} '
            f'textLength="{len(s)*size*0.6:.1f}" lengthAdjust="spacingAndGlyphs">{escape(s)}</text>')

def save(name, w, h, body):
    (chips/f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n')

def box(w, h, stroke):
    return f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="8" fill="{BG}" stroke="{stroke}" stroke-width="1.5"/>'

def link(repo, img, extra=""):
    return f'<a href="https://github.com/Tschonitsch/{repo}"><img src="chips/{img}.svg" alt="{repo}"{extra}></a>'

def prompt(name, cmd):
    w = int((len(cmd)+2)*9.6) + 8
    save(name, w, 30, text(2, 21, "❯", GREEN, 16, "bold") + text(21, 21, cmd, GREEN if False else "#859289", 16, "bold"))
    return f'<img src="chips/{name}.svg" alt="{cmd}">'

md = [None]
md = ['<p align="center">', '  <img src="terminal.svg" width="100%" alt="githubfetch of Tschonitsch: Arch Linux, Hyprland, zsh, kitty, Neovim, Sofle keyboard">', '</p>', '',
      f'<p>{prompt("p-dotfiles", "ls ~/dotfiles")}</p>', '', '<p>']
groups = [("desktop", BLUE, ["hypr","quickshell","waybar","matugen"]),
          ("terminal", GREEN, ["kitty","zsh","tmux","fzf","fastfetch"]),
          ("apps", PINK, ["nvim","superfile","rmpc"])]
for label, color, repos in groups:
    save(f"l-{label}", 108, 34, f'<rect width="108" height="34" rx="8" fill="{color}"/>' + text((108-len(label)*8.4)/2, 22, label, BG, 14, "bold"))
    row = [f'<img src="chips/l-{label}.svg" alt="{label}">']
    for r in repos:
        w = int(len(r)*8.4) + 28
        save(r, w, 34, box(w, 34, color) + text(14, 22, r, color))
        row.append(link(r, r))
    md.append(" ".join(row) + "<br>")
md += ['</p>', '', f'<p>{prompt("p-projects", "ls ~/projects")}</p>', '', '<p align="center">']
projects = [("zmk-config","Sofle split keyboard (ZMK)",YELLOW), 
   ("scripts","shell tools",BLUE),
  ("ascii","ASCII and Unicode art",PINK),
  ("quickshell","Hyprland desktop shell (by AI)",GREEN)]
for i,(r,d,color) in enumerate(projects):
    save(f"card-{r}", 410, 76, box(410, 76, "#475258") + f'<rect x="14" y="16" width="4" height="44" rx="2" fill="{color}"/>'
         + text(32, 33, r, color, 16, "bold") + text(32, 56, d, FG, 13))
    md.append(link(r, f"card-{r}", ' width="49%"'))
md.append('</p>')
md += ['', f'<p>{prompt("p-activity", "git activity")}</p>', '', '<p><img src="activity.svg" width="100%" alt="GitHub contribution graph"></p>']
for svg in chips.glob("*.svg"):
    if not svg.stem.endswith("-light"):
        save_light(svg)


def themed(match):
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="{match[1]}-light.svg">'
            f'{match[0]}</picture>')


readme = re.sub(r'<img src="([^"]+)\.svg"[^>]*>', themed, "\n".join(md))
(root/"README.md").write_text(readme + "\n")
