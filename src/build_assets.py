"""Builds the mail kit: PNG icons and play-few-times GIFs from SVG.
Needs rsvg-convert and ffmpeg on PATH. Run from the kit folder."""
import math, os, shutil, subprocess, tempfile

BLUE, GREEN, RED, AMBER, GREY, WHITE = "#0B57D0", "#146C2E", "#B3261E", "#7D5700", "#444746", "#FFFFFF"
PANEL, MINT, ROSE, TRACK = "#D3E3FD", "#C4EED0", "#F9DEDC", "#E1E3E1"

# 24-unit stroke icons, rounded joins
ICONS = {
 "investing": (GREEN, '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>'),
 "banking": (BLUE, '<path d="M3 10l9-6 9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>'),
 "bills": (AMBER, '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>'),
 "orders": (AMBER, '<path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z"/><path d="M3 7.5 12 12l9-4.5M12 12v9"/>'),
 "careers": (AMBER, '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5h6v2M3 13h18"/>'),
 "academic": (BLUE, '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.5 3 3 6 3s6-1.5 6-3v-5"/>'),
 "cloud": (BLUE, '<path d="M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 9.5 4.3 4.3 0 0 0 7 18z"/>'),
 "security": (GREEN, '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>'),
 "security-alert": (RED, '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M12 8v5M12 16.5v.01"/>'),
 "ai": (BLUE, '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7z"/>'),
 "news": (GREY, '<rect x="3" y="5" width="14" height="14" rx="2"/><path d="M17 9h3v8a2 2 0 0 1-2 2M7 9h6M7 13h6M7 16h4"/>'),
 "personal": (GREY, '<circle cx="12" cy="8" r="4"/><path d="M4 20c1.5-4 4.5-6 8-6s6.5 2 8 6"/>'),
 "nonprofit": (RED, '<path d="M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.5-7 10-7 10z"/>'),
 "recruit": (BLUE, '<circle cx="10" cy="8" r="4"/><path d="M3 20c1.3-3.6 4-5.5 7-5.5M18 13v6M15 16h6"/>'),
 "events": (AMBER, '<path d="M4 7h16v3a2 2 0 0 0 0 4v3H4v-3a2 2 0 0 0 0-4z"/><path d="M14 7v2M14 11v2M14 15v2"/>'),
 "mail": (BLUE, '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M3.5 7.5 12 13l8.5-5.5"/>'),
 "clock": (RED, '<circle cx="12" cy="12" r="8"/><path d="M12 8v4l2.5 2"/>'),
 "check": (GREEN, '<path d="M6 12.5l4 4 8-9"/>'),
 "calendar": (BLUE, '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'),
 "task": (GREEN, '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/>'),
 "doc": (BLUE, '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>'),
 "rupee": (GREEN, '<path d="M7 5h10M7 9h10M7 5h3.5a4 4 0 0 1 0 8H7l7 7"/>'),
 "warning": (RED, '<path d="M12 4l9 16H3z"/><path d="M12 10v4M12 17v.01"/>'),
 "open": (BLUE, '<path d="M8 16l8-8M9 8h7v7"/>'),
 "bell": (BLUE, '<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 20a2 2 0 0 0 4 0"/>'),
 "truck": (AMBER, '<path d="M3 7h11v9H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>'),
 "meeting": (BLUE, '<rect x="3" y="7" width="13" height="10" rx="2"/><path d="M16 10l5-3v10l-5-3z"/>'),
 "money": (GREEN, '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h3"/>'),
}

def icon_svg(body, color, px=96):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')

def rsvg(svg_text, out_png, w=None):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
        f.write(svg_text); p = f.name
    cmd = ["rsvg-convert", p, "-o", out_png] + (["-w", str(w)] if w else [])
    subprocess.run(cmd, check=True); os.unlink(p)

def ease(t): return 1 - (1 - t) ** 3
def back(t, s=1.7): t -= 1; return t * t * ((s + 1) * t + s) + 1
def clamp(x): return max(0.0, min(1.0, x))
def seg(t, a, b): return clamp((t - a) / (b - a))

def make_gif(name, frame_fn, size, n=36, fps=30, loops=2):
    w, h = size
    d = tempfile.mkdtemp()
    for i in range(n):
        t = i / (n - 1)
        rsvg(frame_fn(t), os.path.join(d, f"f{i:03d}.png"), w * 2)
    # hold the last frame a little
    for k in range(10):
        shutil.copy(os.path.join(d, f"f{n-1:03d}.png"), os.path.join(d, f"f{n+k:03d}.png"))
    out = f"gif/{name}.gif"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(d, "f%03d.png"),
                    "-vf", "split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none",
                    "-loop", str(loops), out], check=True)
    shutil.rmtree(d)
    return out

def svg(w, h, bg, inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect width="{w}" height="{h}" fill="{bg}"/>{inner}</svg>')

# ---------- GIF frames (drawn at 1x, rendered at 2x) ----------
def pulse(bg):
    def f(t):
        r = 4 + 8 * ease(t); a = 0.45 * (1 - t)
        return svg(24, 24, bg, f'<circle cx="12" cy="12" r="{r:.2f}" fill="{RED}" opacity="{a:.3f}"/><circle cx="12" cy="12" r="4" fill="{RED}"/>')
    return f

def check_draw(t):
    s = back(seg(t, 0, .45)); L = 22; off = L * (1 - ease(seg(t, .4, .9)))
    return svg(48, 48, WHITE, f'<g transform="translate(24 24) scale({s:.3f}) translate(-24 -24)"><circle cx="24" cy="24" r="22" fill="{MINT}"/></g>'
               f'<path d="M15 25l6 6 12-13" fill="none" stroke="{GREEN}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L}" stroke-dashoffset="{off:.2f}"/>')

def ring(t):
    C = 2 * math.pi * 50; p = 0.82 * ease(t)
    return svg(120, 120, WHITE, f'<circle cx="60" cy="60" r="50" fill="none" stroke="{TRACK}" stroke-width="10"/>'
               f'<circle cx="60" cy="60" r="50" fill="none" stroke="{RED}" stroke-width="10" stroke-linecap="round" stroke-dasharray="{C:.2f}" stroke-dashoffset="{C*(1-p):.2f}" transform="rotate(-90 60 60)"/>')

def bell(t):
    ang = 16 * math.sin(t * math.pi * 6) * (1 - ease(t)); b = back(seg(t, .55, .9))
    return svg(64, 64, WHITE, f'<g transform="rotate({ang:.2f} 32 14)"><path d="M18 42v-12a14 14 0 0 1 28 0v12l4 4H14z" fill="{WHITE}" stroke="#1F1F1F" stroke-width="2" stroke-linejoin="round"/>'
               f'<path d="M27 50a5 5 0 0 0 10 0" fill="none" stroke="#1F1F1F" stroke-width="2" stroke-linecap="round"/></g>'
               f'<g transform="translate(46 16) scale({b:.3f})"><circle r="7" fill="{RED}"/></g>')

def all_clear(t):
    s = back(seg(t, 0, .4)); rays = ease(seg(t, .3, 1)); L = 26; off = L * (1 - ease(seg(t, .35, .75)))
    ray = "".join(f'<line x1="{48+30*math.cos(a):.1f}" y1="{48+30*math.sin(a):.1f}" x2="{48+(30+8*rays)*math.cos(a):.1f}" y2="{48+(30+8*rays)*math.sin(a):.1f}" stroke="{GREEN}" stroke-width="3" stroke-linecap="round" opacity="{rays:.2f}"/>'
                  for a in [k * math.pi / 4 for k in range(8)])
    return svg(96, 96, WHITE, ray + f'<g transform="translate(48 48) scale({s:.3f})"><circle r="22" fill="{WHITE}" stroke="#1F1F1F" stroke-width="2"/></g>'
               f'<path d="M37 49l7 7 14-15" fill="none" stroke="{GREEN}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L}" stroke-dashoffset="{off:.2f}"/>')

def calendar_pop(t):
    b = back(seg(t, .4, .85))
    return svg(64, 64, WHITE, f'<rect x="10" y="14" width="44" height="40" rx="6" fill="{WHITE}" stroke="#1F1F1F" stroke-width="2"/><path d="M10 25h44" stroke="#1F1F1F" stroke-width="2"/>'
               f'<path d="M22 9v9M42 9v9" stroke="#1F1F1F" stroke-width="2" stroke-linecap="round"/>'
               f'<g transform="translate(32 40) scale({b:.3f})"><circle r="10" fill="{MINT}"/><path d="M-5 0l3.5 3.5 6.5-7" fill="none" stroke="{GREEN}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>')

def sparkle(t):
    s = back(seg(t, 0, .5)); rot = 45 * (1 - ease(seg(t, 0, .6))); tw = 0.5 + 0.5 * math.sin(t * math.pi * 4)
    star = lambda cx, cy, r: f'M{cx} {cy-r}L{cx+r*.28:.2f} {cy-r*.28:.2f}L{cx+r} {cy}L{cx+r*.28:.2f} {cy+r*.28:.2f}L{cx} {cy+r}L{cx-r*.28:.2f} {cy+r*.28:.2f}L{cx-r} {cy}L{cx-r*.28:.2f} {cy-r*.28:.2f}Z'
    return svg(64, 64, WHITE, f'<g transform="translate(28 34) rotate({rot:.1f}) scale({s:.3f}) translate(-28 -34)"><path d="{star(28,34,18)}" fill="{WHITE}" stroke="#1F1F1F" stroke-width="2" stroke-linejoin="round"/></g>'
               f'<path d="{star(48,16,7)}" fill="{BLUE}" opacity="{tw*seg(t,.3,.5):.2f}"/>')

def briefcase(t):
    y = -30 * (1 - back(seg(t, 0, .55))); tw = seg(t, .55, .8)
    return svg(64, 64, WHITE, f'<g transform="translate(0 {y:.2f})"><rect x="12" y="22" width="40" height="28" rx="5" fill="{WHITE}" stroke="#1F1F1F" stroke-width="2"/>'
               f'<path d="M25 22v-5h14v5M12 34h40" fill="none" stroke="#1F1F1F" stroke-width="2"/></g>'
               f'<g transform="translate(50 14) scale({back(tw):.3f})"><circle r="6" fill="{BLUE}"/><path d="M-2.5 0l1.8 1.8 3.2-3.6" fill="none" stroke="{WHITE}" stroke-width="1.6" stroke-linecap="round"/></g>')

def sparkline(t):
    pts = [(8, 50), (36, 42), (60, 46), (88, 30), (112, 34), (140, 16), (152, 12)]
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)); off = L * (1 - ease(seg(t, 0, .75)))
    b = back(seg(t, .7, .95))
    return svg(160, 64, WHITE, f'<path d="{d}" fill="none" stroke="{GREEN}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L:.1f}" stroke-dashoffset="{off:.1f}"/>'
               f'<g transform="translate(152 12) scale({b:.3f})"><circle r="5" fill="{GREEN}"/><circle r="9" fill="{GREEN}" opacity=".2"/></g>')

def shield(t):
    y = 14 + 30 * ease(seg(t, 0, .6)); L = 20; off = L * (1 - ease(seg(t, .55, .9)))
    return svg(64, 64, WHITE, f'<defs><clipPath id="c"><path d="M32 8l18 7v13c0 11-8 20-18 25-10-5-18-14-18-25V15z"/></clipPath></defs>'
               f'<path d="M32 8l18 7v13c0 11-8 20-18 25-10-5-18-14-18-25V15z" fill="{MINT}" stroke="#1F1F1F" stroke-width="2" stroke-linejoin="round"/>'
               f'<rect x="10" y="{y:.1f}" width="44" height="3" fill="{GREEN}" opacity="{(1-seg(t,.55,.7))*.6:.2f}" clip-path="url(#c)"/>'
               f'<path d="M24 31l6 6 11-12" fill="none" stroke="{GREEN}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L}" stroke-dashoffset="{off:.2f}"/>')

def shield_alert(t):
    s = back(seg(t, 0, .45)); bang = seg(t, .45, .7); dot = back(seg(t, .65, .9))
    return svg(64, 64, WHITE, f'<g transform="translate(32 30) scale({s:.3f}) translate(-32 -30)"><path d="M32 8l18 7v13c0 11-8 20-18 25-10-5-18-14-18-25V15z" fill="{ROSE}" stroke="#1F1F1F" stroke-width="2" stroke-linejoin="round"/></g>'
               f'<line x1="32" y1="20" x2="32" y2="{20+12*ease(bang):.1f}" stroke="{RED}" stroke-width="4" stroke-linecap="round" opacity="{1 if bang>0 else 0}"/>'
               f'<g transform="translate(32 40) scale({dot:.3f})"><circle r="2.6" fill="{RED}"/></g>')

def truck(t):
    x = 8 + 74 * ease(seg(t, 0, .85))
    dots = "".join(f'<circle cx="{cx}" cy="38" r="5" fill="{AMBER if cx <= x+16 else TRACK}"/>' for cx in (16, 56, 96, 120))
    return svg(128, 48, WHITE, f'<line x1="16" y1="38" x2="120" y2="38" stroke="{TRACK}" stroke-width="3"/>{dots}'
               f'<g transform="translate({x:.1f} 6)"><rect x="0" y="4" width="20" height="14" rx="2" fill="{WHITE}" stroke="#1F1F1F" stroke-width="1.8"/>'
               f'<path d="M20 8h7l5 5v5H20z" fill="{WHITE}" stroke="#1F1F1F" stroke-width="1.8" stroke-linejoin="round"/>'
               f'<circle cx="7" cy="20" r="3" fill="#1F1F1F"/><circle cx="26" cy="20" r="3" fill="#1F1F1F"/></g>')

GIFS = {
 "pulse-white": (pulse(WHITE), (24, 24), 30), "pulse-rose": (pulse(ROSE), (24, 24), 30),
 "check": (check_draw, (48, 48), 36), "ring": (ring, (120, 120), 40), "bell": (bell, (64, 64), 44),
 "all-clear": (all_clear, (96, 96), 44), "calendar": (calendar_pop, (64, 64), 36), "sparkle": (sparkle, (64, 64), 44),
 "briefcase": (briefcase, (64, 64), 40), "sparkline": (sparkline, (160, 64), 44), "shield": (shield, (64, 64), 44),
 "truck": (truck, (128, 48), 44), "shield-alert": (shield_alert, (64, 64), 40),
}

if __name__ == "__main__":
    for name, (color, body) in ICONS.items():
        rsvg(icon_svg(body, color), f"icons/{name}.png")
        rsvg(icon_svg(body, WHITE), f"icons/{name}-white.png")
    for name, (fn, size, n) in GIFS.items():
        make_gif(name, fn, size, n)
    print(len(ICONS) * 2, "icons;", len(GIFS), "gifs")
