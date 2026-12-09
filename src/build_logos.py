"""Logo marks in Google's product-icon style (flat four-colour segments, rounded geometry).
Original marks, not Google's own logos. Writes logo/NAME.png (static) and logo/NAME.gif (assembles once, then rests).
Run from the kit folder: python3 src/build_logos.py"""
import os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_assets import rsvg, back, seg

B, R, Y, G = "#4285F4", "#EA4335", "#FBBC04", "#34A853"

def part(svg, k, n, t, cx=32, cy=32):
    s = back(seg(t, k * 0.12, k * 0.12 + 0.45))
    return f'<g transform="translate({cx} {cy}) scale({s:.3f}) translate({-cx} {-cy})">{svg}</g>'

def digest(t):
    parts = [f'<rect x="8" y="12" width="48" height="10" rx="5" fill="{B}"/>',
             f'<rect x="8" y="27" width="34" height="10" rx="5" fill="{R}"/>',
             f'<rect x="8" y="42" width="24" height="10" rx="5" fill="{Y}"/>',
             f'<circle cx="47" cy="47" r="10" fill="{G}"/><path d="M42 47l3.5 3.5 6.5-7" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>']
    centres = [(32, 17), (25, 32), (20, 47), (47, 47)]
    return "".join(part(p, k, 4, t, *centres[k]) for k, p in enumerate(parts))

def jobs(t):
    parts = [f'<path d="M23 18v-4a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4v4" fill="none" stroke="{Y}" stroke-width="5" stroke-linecap="round"/>',
             f'<path d="M6 26a6 6 0 0 1 6-6h40a6 6 0 0 1 6 6v8H6z" fill="{B}"/>',
             f'<path d="M6 38h52v12a6 6 0 0 1-6 6H12a6 6 0 0 1-6-6z" fill="{G}"/>',
             f'<rect x="26" y="30" width="12" height="12" rx="3" fill="{R}"/>']
    centres = [(32, 14), (32, 27), (32, 47), (32, 36)]
    return "".join(part(p, k, 4, t, *centres[k]) for k, p in enumerate(parts))

def briefing(t):
    petal = lambda rot, c: f'<path d="M32 32 C42 26 40 12 32 3 C24 12 22 26 32 32z" fill="{c}" transform="rotate({rot} 32 32)"/>'
    parts = [petal(0, B), petal(90, R), petal(180, Y), petal(270, G)]
    return "".join(part(p, k, 4, t) for k, p in enumerate(parts)) + f'<circle cx="32" cy="32" r="{3*seg(t,.6,.8):.2f}" fill="#fff"/>'

def tendworks(t):
    parts = [f'<rect x="8" y="30" width="14" height="26" rx="4" fill="{G}"/>',
             f'<rect x="25" y="10" width="14" height="46" rx="4" fill="{B}"/>',
             f'<rect x="42" y="22" width="14" height="34" rx="4" fill="{Y}"/>',
             f'<circle cx="49" cy="12" r="6" fill="{R}"/>']
    centres = [(15, 43), (32, 33), (49, 39), (49, 12)]
    return "".join(part(p, k, 4, t, *centres[k]) for k, p in enumerate(parts))

def money(t):
    parts = [f'<rect x="8" y="42" width="34" height="12" rx="6" fill="{B}"/>',
             f'<rect x="8" y="27" width="34" height="12" rx="6" fill="{G}"/>',
             f'<rect x="8" y="12" width="34" height="12" rx="6" fill="{Y}"/>',
             f'<circle cx="48" cy="44" r="11" fill="{R}"/><path d="M48 50v-12m-5 5l5-5 5 5" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>']
    centres = [(25, 48), (25, 33), (25, 18), (48, 44)]
    return "".join(part(p, k, 4, t, *centres[k]) for k, p in enumerate(parts))

def security(t):
    parts = [f'<path d="M32 5L9 13v17c0 14 10 24 23 29z" fill="{B}"/>',
             f'<path d="M32 5l23 8v17c0 14-10 24-23 29z" fill="{G}"/>',
             f'<circle cx="32" cy="28" r="8" fill="{Y}"/>',
             f'<rect x="29" y="31" width="6" height="13" rx="3" fill="{R}"/>']
    centres = [(20, 32), (44, 32), (32, 28), (32, 38)]
    return "".join(part(p, k, 4, t, *centres[k]) for k, p in enumerate(parts))

def week(t):
    parts = [f'<rect x="7" y="12" width="50" height="45" rx="9" fill="{B}"/>',
             f'<path d="M7 21a9 9 0 0 1 9-9h32a9 9 0 0 1 9 9v5H7z" fill="{R}"/>',
             f'<rect x="15" y="33" width="14" height="14" rx="4" fill="{Y}"/>',
             f'<rect x="35" y="33" width="14" height="14" rx="4" fill="{G}"/>']
    centres = [(32, 35), (32, 19), (22, 40), (42, 40)]
    return "".join(part(p, k, 4, t, *centres[k]) for k, p in enumerate(parts))

def cloud(t):
    parts = [f'<circle cx="22" cy="36" r="12" fill="{B}"/>',
             f'<circle cx="36" cy="27" r="15" fill="{R}"/>',
             f'<circle cx="47" cy="39" r="10" fill="{Y}"/>',
             f'<rect x="10" y="38" width="47" height="14" rx="7" fill="{G}"/>']
    centres = [(22, 36), (36, 27), (47, 39), (33, 45)]
    return "".join(part(p, k, 4, t, *centres[k]) for k, p in enumerate(parts))

MARKS = {"money": money, "security": security, "week": week, "cloud": cloud, "tendworks": tendworks, "digest": digest, "jobs": jobs, "briefing": briefing}
svg = lambda body: f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><rect width="64" height="64" fill="#FFFFFF"/>{body}</svg>'

for name, fn in MARKS.items():
    rsvg(svg(fn(1.0)), f"logo/{name}.png", 128)
    d = tempfile.mkdtemp(); n = 30
    for i in range(n):
        rsvg(svg(fn(i / (n - 1))), os.path.join(d, f"f{i:03d}.png"), 128)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(d, "f%03d.png"),
                    "-vf", "split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none", "-loop", "-1", f"logo/{name}.gif"], check=True)
    shutil.rmtree(d)
print("logos:", sorted(os.listdir("logo")))
