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

INK = "#1F1F1F"
def coins(t):
    out = ""
    for i in range(4):
        d = seg(t, i*0.15, i*0.15+0.4); y = 50 - i*8 - 30*(1-back(d)) if d > 0 else -20
        out += f'<ellipse cx="32" cy="{y:.1f}" rx="16" ry="5" fill="{MINT}" stroke="{INK}" stroke-width="2" opacity="{1 if d>0 else 0}"/>'
    return svg(64, 64, WHITE, out)

def box_open(t):
    a = 60 * ease(seg(t, .3, .7)); up = 14 * back(seg(t, .55, .95))
    return svg(64, 64, WHITE, f'<g transform="translate(0 {-up:.1f})"><circle cx="32" cy="30" r="5" fill="{AMBER}" opacity="{seg(t,.55,.7):.2f}"/></g>'
        f'<rect x="14" y="30" width="36" height="24" rx="3" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>'
        f'<g transform="rotate({-a:.1f} 14 30)"><path d="M14 30h18l-4-8H10z" fill="#FFE7A8" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>'
        f'<g transform="rotate({a:.1f} 50 30)"><path d="M50 30H32l4-8h18z" fill="#FFE7A8" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>')

def cap(t):
    y = -30 * (1 - back(seg(t, 0, .5))); sw = 10 * math.sin(seg(t, .5, 1) * math.pi * 3) * (1 - seg(t, .5, 1))
    return svg(64, 64, WHITE, f'<g transform="translate(0 {y:.1f})"><path d="M8 26l24-12 24 12-24 12z" fill="{BLUE}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M18 31v9c0 3 6 6 14 6s14-3 14-6v-9" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>'
        f'<g transform="rotate({sw:.1f} 52 28)"><path d="M52 28v14" stroke="{INK}" stroke-width="2"/><circle cx="52" cy="44" r="3" fill="#FBBC04" stroke="{INK}" stroke-width="1.5"/></g></g>')

def cloud_sync(t):
    rot = 360 * ease(seg(t, .2, .9))
    return svg(64, 64, WHITE, f'<path d="M18 46h28a10 10 0 0 0 1-20 14 14 0 0 0-27-2 11 11 0 0 0-2 22z" fill="{BLUE}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<g transform="rotate({rot:.1f} 32 34)"><path d="M26 34a6 6 0 0 1 10-4.5M38 34a6 6 0 0 1-10 4.5" fill="none" stroke="{WHITE}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M36 26v4h-4M28 42v-4h4" fill="none" stroke="{WHITE}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>')

def doc_write(t):
    lines = ""
    for i, w in enumerate([22, 18, 22, 12]):
        d = ease(seg(t, .1 + i*.18, .3 + i*.18))
        lines += f'<line x1="20" y1="{24+i*7}" x2="{20+w*d:.1f}" y2="{24+i*7}" stroke="{BLUE if i==0 else "#A8C7FA"}" stroke-width="3" stroke-linecap="round"/>'
    return svg(64, 64, WHITE, f'<path d="M14 8h26l10 10v38H14z" fill="{WHITE}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/><path d="M40 8v10h10" fill="none" stroke="{INK}" stroke-width="2"/>' + lines)

def envelope(t):
    flap = 1 - 2 * ease(seg(t, .2, .55)); up = 16 * back(seg(t, .5, .9))
    return svg(64, 64, WHITE, f'<g transform="translate(0 {-up:.1f})"><rect x="18" y="24" width="28" height="20" rx="2" fill="{WHITE}" stroke="{INK}" stroke-width="1.6" opacity="{seg(t,.45,.55):.2f}"/>'
        f'<line x1="23" y1="31" x2="41" y2="31" stroke="{BLUE}" stroke-width="2.4" stroke-linecap="round" opacity="{seg(t,.45,.55):.2f}"/></g>'
        f'<rect x="10" y="26" width="44" height="28" rx="4" fill="{BLUE}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M10 26l22 {14*flap:.1f} 22 {-14*flap*0:.1f}" fill="none"/><path d="M10 26 L32 {26+14*flap:.1f} L54 26" fill="#A8C7FA" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>')

def hourglass(t):
    r = 180 * ease(seg(t, 0, .25)); sand = seg(t, .25, 1)
    top = 12 * (1 - sand); bot = 12 * sand
    return svg(64, 64, WHITE, f'<g transform="rotate({r:.1f} 32 32)"><path d="M20 10h24M20 54h24" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M22 10c0 12 10 14 10 22s-10 10-10 22h20c0-12-10-14-10-22s10-10 10-22z" fill="{WHITE}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>'
        f'<path d="M{32-top*0.8:.1f} {22-top*0.2:.1f}h{top*1.6:.1f}l{-top*0.8:.1f} {top*0.8:.1f}z" fill="{RED}" opacity="{1 if r>=179 else 0}"/>'
        f'<path d="M{32-bot*0.9:.1f} 52h{bot*1.8:.1f}l{-bot*0.9:.1f} {-bot:.1f}z" fill="{RED}" opacity="{1 if r>=179 else 0}"/>'
        f'<line x1="32" y1="30" x2="32" y2="50" stroke="{RED}" stroke-width="1.6" opacity="{(1 if 0<sand<1 else 0)}"/>')

def bars(t):
    out = ""
    for i, h in enumerate([14, 24, 18, 34]):
        d = back(seg(t, i*.12, i*.12+.45)); hh = h * d
        out += f'<rect x="{12+i*11}" y="{52-hh:.1f}" width="8" height="{hh:.1f}" rx="2" fill="{GREEN if i==3 else MINT}" stroke="{INK}" stroke-width="1.6"/>'
    return svg(64, 64, WHITE, f'<line x1="8" y1="53" x2="56" y2="53" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>' + out)

def magnifier(t):
    x = 22 + 16 * math.sin(seg(t, 0, .8) * math.pi * 2) * (1 - seg(t, .6, .9)); hit = back(seg(t, .75, 1))
    return svg(64, 64, WHITE, f'<line x1="12" y1="20" x2="52" y2="20" stroke="#E1E3E1" stroke-width="3" stroke-linecap="round"/><line x1="12" y1="30" x2="44" y2="30" stroke="#E1E3E1" stroke-width="3" stroke-linecap="round"/>'
        f'<line x1="12" y1="40" x2="48" y2="40" stroke="#E1E3E1" stroke-width="3" stroke-linecap="round"/>'
        f'<line x1="18" y1="30" x2="{18+18*hit:.1f}" y2="30" stroke="#FBBC04" stroke-width="5" stroke-linecap="round" opacity=".7"/>'
        f'<g transform="translate({x:.1f} 0)"><circle cx="10" cy="28" r="10" fill="{BLUE}" fill-opacity=".25" stroke="{INK}" stroke-width="2.4"/><path d="M17 35l8 8" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"/></g>')

def megaphone(t):
    w = seg(t, .3, 1)
    waves = "".join(f'<path d="M{46+i*6} {26-i*3}q{4+i} {6+i*3} 0 {12+i*6}" fill="none" stroke="{BLUE}" stroke-width="2.4" stroke-linecap="round" opacity="{max(0, 1 - abs(((w*3 - i) % 3) - 0.5)):.2f}"/>' for i in range(3))
    k = 4 * math.sin(t * math.pi * 6) * (1 - t)
    return svg(64, 64, WHITE, f'<g transform="rotate({k:.1f} 24 32)"><path d="M12 26h8l20-10v32L20 38h-8z" fill="#FFE7A8" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/><path d="M18 38l3 10h6l-2-10" fill="{WHITE}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>' + waves)

def heart(t):
    b = 1 + 0.18 * math.sin(seg(t, .2, 1) * math.pi * 4) * (1 - seg(t, .6, 1)); s0 = back(seg(t, 0, .3)) * b
    return svg(64, 64, WHITE, f'<g transform="translate(32 34) scale({s0:.3f}) translate(-32 -34)"><path d="M32 52s-18-11-18-25a10 10 0 0 1 18-6 10 10 0 0 1 18 6c0 14-18 25-18 25z" fill="{ROSE}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>')

def lock(t):
    up = 8 * (1 - ease(seg(t, .3, .6))); L = 20; off = L * (1 - ease(seg(t, .6, .95)))
    return svg(64, 64, WHITE, f'<path d="M22 30v-{8+up:.1f}a10 10 0 0 1 20 0v{8+up:.1f}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" transform="translate(0 {-up:.1f})"/>'
        f'<rect x="16" y="28" width="32" height="26" rx="5" fill="{MINT}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M25 41l5 5 9-10" fill="none" stroke="{GREEN}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L}" stroke-dashoffset="{off:.1f}"/>')

def rocket(t):
    y = 18 * (1 - back(seg(t, 0, .6))); fl = 4 + 3 * math.sin(t * math.pi * 10)
    return svg(64, 64, WHITE, f'<g transform="translate(0 {y:.1f})"><path d="M32 52l-4 {fl:.1f}h8z" fill="#FBBC04" opacity="{seg(t,.1,.2):.2f}"/>'
        f'<path d="M32 8c8 6 10 16 8 30H24c-2-14 0-24 8-30z" fill="{WHITE}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<circle cx="32" cy="24" r="4" fill="{BLUE}" stroke="{INK}" stroke-width="1.6"/><path d="M24 34l-6 8v6l7-4M40 34l6 8v6l-7-4" fill="{ROSE}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/></g>')

def ticket(t):
    sl = 40 * (1 - back(seg(t, 0, .5))); stamp = back(seg(t, .55, .85))
    return svg(64, 64, WHITE, f'<g transform="translate({sl:.1f} 0) rotate(-8 32 32)"><path d="M10 22h44v7a4 4 0 0 0 0 8v7H10v-7a4 4 0 0 0 0-8z" fill="#FFE7A8" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M40 22v22" stroke="{INK}" stroke-width="1.6" stroke-dasharray="3 3"/>'
        f'<g transform="translate(25 33) scale({stamp:.3f})"><circle r="7" fill="none" stroke="{RED}" stroke-width="2.2"/><path d="M-3 0l2 2 4-4" fill="none" stroke="{RED}" stroke-width="2" stroke-linecap="round"/></g></g>')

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
 "coins": (coins, (64, 64), 40), "box-open": (box_open, (64, 64), 40), "cap": (cap, (64, 64), 44), "cloud-sync": (cloud_sync, (64, 64), 40),
 "doc-write": (doc_write, (64, 64), 44), "envelope": (envelope, (64, 64), 40), "hourglass": (hourglass, (64, 64), 48), "bars": (bars, (64, 64), 40),
 "magnifier": (magnifier, (64, 64), 48), "megaphone": (megaphone, (64, 64), 44), "heart": (heart, (64, 64), 44), "lock": (lock, (64, 64), 40),
 "rocket": (rocket, (64, 64), 40), "ticket": (ticket, (64, 64), 40),
}

if __name__ == "__main__":
    for name, (color, body) in ICONS.items():
        rsvg(icon_svg(body, color), f"icons/{name}.png")
        rsvg(icon_svg(body, WHITE), f"icons/{name}-white.png")
    for name, (fn, size, n) in GIFS.items():
        make_gif(name, fn, size, n)
    print(len(ICONS) * 2, "icons;", len(GIFS), "gifs")
