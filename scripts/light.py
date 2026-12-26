"""Write a light Everforest copy (name-light.svg) next to a dark SVG."""
import pathlib
import re

# Official Everforest light "medium" palette (sainnhe/everforest)
LIGHT = {"#2d353b": "#fdf6e3", "#d3c6aa": "#5c6a72", "#859289": "#829181", "#475258": "#e0dcc7",
         "#7fbbb3": "#3a94c5", "#a7c080": "#8da101", "#d699b6": "#df69ba", "#dbbc7f": "#dfa000",
         "#e67e80": "#f85552", "#83c092": "#35a77c", "#9da9a0": "#a6b0a0",
         # contribution graph
         "#3d484d": "#e6e2cc", "#53664f": "#d3da9f", "#6f8960": "#bac66b", "#8ba56f": "#a3b336"}


def save_light(path):
    path = pathlib.Path(path)
    svg = re.sub(r"#[0-9a-fA-F]{6}", lambda h: LIGHT.get(h[0].lower(), h[0]), path.read_text())
    path.with_name(path.stem + "-light.svg").write_text(svg)
