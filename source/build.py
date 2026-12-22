"""Draws every picture on the profile. Run: pip install fonttools brotli && python3 source/build.py
Text becomes vector outlines, because GitHub does not load web fonts inside README images."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import math
H = Path(__file__).parent; OUT = H.parent / "assets"
FONTS = {k: TTFont(H / f"fonts/{k}.woff2") for k in ("pixel", "body")}

INK, TEAL, DEEP = "#12302f", "#17504c", "#0d2726"
CORAL, PEACH, CREAM = "#f4633f", "#ffb36b", "#fff3da"
MINT, MINTD, SUN, RED = "#96dfb4", "#5cb98a", "#ffd766", "#a32a2a"

def text(s, x, y, size, fill, font="pixel", anchor="start"):
    f = FONTS[font]; gs, cm = f.getGlyphSet(), f.getBestCmap()
    k = size / f["head"].unitsPerEm
    names = [cm[ord(c)] for c in s]
    w = sum(gs[n].width for n in names) * k
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += gs[n].width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

def r(x, y, w, h, c, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{c}"{" " + extra if extra else ""}/>'

def mascot(x, y, u, c=MINT, d=MINTD, hat=None, cls="", arms="", eye=INK):
    """The GitHub identicon as a character. x is its centre, y the ground. Hat, gap, head, body, legs."""
    X, Y = x - 2.5 * u, y - 5 * u; s = u * .22; e = u * .17
    hat = hat if hat is not None else r(X+u, Y, 3*u, u, c) + r(X+u, Y+u-s, 3*u, s, d)
    return (f'<g class="{cls}"><g class="hat">{hat}</g>' + r(X+2*u, Y+2*u, u, u, c)
      + f'<g class="eyes">{r(X+2.2*u, Y+2.35*u, e, e*1.7, eye)}{r(X+2.63*u, Y+2.35*u, e, e*1.7, eye)}</g>'
      + r(X, Y+3*u, 5*u, u, c) + r(X, Y+4*u-s, 5*u, s, d)
      + r(X+u, Y+4*u, u, u, c) + r(X+3*u, Y+4*u, u, u, c)
      + r(X+2*u-s, Y+4*u, s, u, d) + r(X+4*u-s, Y+4*u, s, u, d) + arms + '</g>')

BASE = """.eyes{animation:blink 4.2s infinite;transform-box:fill-box;transform-origin:center}
@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}
.bob .hat{animation:bob 2.4s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-5px)}}"""

def svg(name, w, h, label, body, css="", rx=20):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
      f'<style>{BASE}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}rect{{shape-rendering:crispEdges}}</style>'
      f'<clipPath id="c"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath><g clip-path="url(#c)">{body}</g></svg>')
    (OUT / f"{name}.svg").write_text(s)

GLYPH = {"S":"01111 10000 10000 01110 00001 00001 11110","I":"11111 00100 00100 00100 00100 00100 11111",
 "M":"10001 11011 10101 10101 10001 10001 10001","B":"11110 10001 10001 11110 10001 10001 11110",
 "L":"10000 10000 10000 10000 10000 10000 11111","N":"10001 11001 10101 10101 10011 10001 10001",
 "E":"11111 10000 10000 11110 10000 10000 11111","K":"10001 10010 10100 11000 10100 10010 10001"}
def runs(row):
    i = 0
    while i < len(row):
        j = i
        while j < len(row) and row[j] == row[i]: j += 1
        if row[i] == "1": yield i, j - i
        i = j

def leaf(cx, cy, s, c):
    return (f'<path transform="translate({cx} {cy}) scale({s})" fill="{c}" d="M0,-100 L14,-66 L30,-72 L26,-36 L58,-56 L50,-22 L96,-12 L70,18 L84,40 L36,32 L8,38 L6,60 L-6,60 L-8,38 L-36,32 L-84,40 L-70,18 L-96,-12 L-50,-22 L-58,-56 L-26,-36 L-30,-72 L-14,-66 Z"/>')

# ------------------------------------------------------------------ hero
def hero():
    W, Hh, G = 1280, 600, 500
    b = [r(0, 0, W, Hh, CORAL)]
    for y, c in ((150, "#f77648"), (235, "#fa8a52"), (305, "#fd9f5e"), (365, PEACH), (415, "#ffc583")):
        b.append(r(0, y, W, Hh - y, c))
        b += [r((i * 211 + y * 3) % W, y - 10, 90, 10, c) for i in range(5)]  # pixel edge
    # stepped sun
    cx, cy, R, st = 930, 300, 200, 20
    for k in range(-R, R, st):
        hw = round(math.sqrt(R*R - (k + st/2)**2) / st) * st
        b.append(r(cx - hw, cy + k, 2 * hw, st + .5, SUN))
    # clouds
    for i, (x, y, s) in enumerate(((620, 130, 1), (1090, 90, 1.25), (330, 270, .8))):
        b.append(f'<g class="cl c{i}" fill="{CREAM}">' + "".join(
          f'<rect x="{x+a*s:g}" y="{y+t*s:g}" width="{w*s:g}" height="{20*s+.5:g}"/>' for a, t, w in ((40,0,60),(20,20,120),(0,40,170))) + '</g>')
    # far hills
    far, near = "#d9583f", "#b64537"
    for x, w, h in ((0,120,70),(80,140,100),(200,120,80),(300,170,50),(470,140,72),(560,120,58),(1150,130,86)):
        b.append(r(x, G-h-40, w, h+40, far))
    # Parliament Hill: Centre Block and Peace Tower
    S, D, CU = "#8c3431", "#6f2729", "#4f9c86"
    bx = 760
    b += [r(bx, 330, 340, 180, S), r(bx-20, 352, 20, 150, S), r(bx+340, 352, 20, 150, S)]
    for x0, w0 in ((bx, 60), (bx+280, 60)):
        for i in range(3): b.append(r(x0 + i*10, 320 - i*12, w0 - i*20, 13, CU))
        b.append(r(x0, 330, w0, 170, D))
    b.append(r(bx+60, 318, 220, 13, CU))
    t = bx + 140
    b += [r(t, 170, 60, 330, S), r(t+40, 170, 20, 330, D), r(t-6, 164, 72, 10, D)]
    for i in range(5): b.append(r(t + 4 + i*6, 151 - i*14, 52 - i*12, 14.5, CU))
    b += [r(t+28.5, 66, 3, 32, D), f'<g class="flag">{r(t+31, 66, 30, 18, RED)}{r(t+39, 66, 14, 18, CREAM)}{r(t+43, 71, 6, 8, RED)}</g>']
    b += [r(t+15, 190, 30, 30, CREAM), r(t+28.5, 194, 3, 13, INK), r(t+28.5, 204, 10, 3, INK)]
    b += [r(t+12+i*14, 236, 8, 44, SUN) for i in range(3)]
    b += [r(bx+12+i*22, 352, 9, 18, SUN if i % 3 else PEACH) for i in range(15) if not 130 < 12+i*22 < 200]
    for x, w, h in ((620,150,40),(1090,190,48),(0,90,34),(200,260,30)): b.append(r(x, G-h-20, w, h+20, near))
    # pines
    for x, s in ((14,1.1),(1268,1.15)):
        for i in range(5): b.append(r(x - (8+i*7)*s, G - (120 - i*22)*s, (16+i*14)*s, 22.5*s, TEAL if i % 2 else INK))
        b.append(r(x-4*s, G-12*s, 8*s, 12*s, DEEP))
    # water
    b += [r(0, G, W, 100, TEAL), r(0, G, W, 10, INK)]
    b += [f'<g class="w w{i%3}">{r((i*173)%1240, 522+(i*29)%70, 50+(i*37)%70, 5, (MINT,"#2d7a70",SUN)[i%3])}</g>' for i in range(20)]
    # name, one group per letter so each can sink when landed on
    u, x0 = 15, 62; top = G - 7*u; xs = []; T = 12.0; hop, rest = .52, .28; css = ""
    k = 0
    for i, ch in enumerate("SIMBIL NESSEK"):
        if ch == " ": continue
        lx = x0 + i*6*u; xs.append(lx + 2.5*u); a = c_ = ""
        for ry, row in enumerate(GLYPH[ch].split()):
            for s, n in runs(row):
                a += r(lx + s*u - 5, top + ry*u - 5, n*u + 10, u + 10, INK)
                a += r(lx + s*u + 6, top + ry*u + 6, n*u, u + .5, INK)
                c_ += r(lx + s*u, top + ry*u, n*u, u + .5, CREAM)
        land = .3 + (k-1)*(hop+rest) + hop if k else T - .9
        p = lambda t: f"{100*t/T:.2f}%"
        css += f"@keyframes l{k}{{0%,{p(land)},{p(land+.3)},100%{{transform:none}}{p(land+.08)}{{transform:translateY(7px)}}}}.l{k}{{animation:l{k} {T}s infinite}}"
        b.append(f'<g class="l{k}">{a}{c_}</g>'); k += 1
    # mascot path: hop the letters, leap off right, come back from the left
    X, Y, HT = [], [], []
    def arc(t0, d, xa, xb, ya, yb, up):
        for q in range(9):
            f = q/8; X.append((t0+d*f, xa+(xb-xa)*f)); Y.append((t0+d*f, ya+(yb-ya)*f - up*4*f*(1-f)))
            HT.append((t0+d*f, -13*math.sin(math.pi*min(1, f*1.0)) if f < 1 else 6))
        HT.append((t0+d+.13, 0))
    X.append((0, xs[0])); Y.append((0, 0)); HT.append((0, 0)); t = .3
    for i in range(11):
        arc(t, hop, xs[i], xs[i+1], 0, 0, 66); t += hop + rest
    arc(t, .7, xs[11], 1400, 0, 150, 90)
    X.append((t+.71, -90)); Y.append((t+.71, 150)); HT.append((t+.84, 0))
    arc(T-1.6, .7, -90, xs[0], 150, 0, 120)
    def kf(n, pts, fmt): return f"@keyframes {n}{{" + "".join(f"{100*a/T:.2f}%{{transform:{fmt(v)}}}" for a, v in sorted(pts)) + f"100%{{transform:{fmt(pts[0][1])}}}}}"
    css += kf("mx", X, lambda v: f"translateX({v:.0f}px)") + kf("my", Y, lambda v: f"translateY({v:.0f}px)") + kf("mh", HT, lambda v: f"translateY({v:.0f}px)")
    css += f".mx{{transform:translateX({xs[0]}px);animation:mx {T}s linear infinite}}.my{{animation:my {T}s linear infinite}}.mx .hat{{animation:mh {T}s linear infinite}}"
    css += """.w{animation:w 3.6s ease-in-out infinite}.w1{animation-delay:-1.2s}.w2{animation-delay:-2.4s}@keyframes w{50%{transform:translateX(26px)}}
.cl{animation:cl 24s ease-in-out infinite alternate}.c1{animation-duration:32s}@keyframes cl{to{transform:translateX(-70px)}}
.flag{animation:fl 1.4s steps(2) infinite}@keyframes fl{50%{transform:translateY(3px)}}"""
    b.append(f'<g class="mx"><g class="my">{mascot(0, top, 16)}</g></g>')
    b += [text("Software Developer", 62, 98, 56, INK), text("Useful apps for real people. Ottawa, Canada", 64, 146, 28, INK, "body")]
    svg("hero", W, Hh, "Simbil Nessek, Software Developer. Useful apps for real people. Ottawa, Canada.", "".join(b), css, 24)

# ------------------------------------------------------------------ Landly
def landly():
    W, Hh = 1280, 520; b = [r(0, 0, W, Hh, "#f3dedb"), f'<circle cx="1010" cy="190" r="330" fill="{CREAM}"/>']
    b.append('<path d="M0 520V430C220 350 420 440 640 400S1040 320 1280 380V520Z" fill="#c9ead6"/>')
    b.append('<path d="M420 520C560 430 760 500 860 440S900 390 1000 372" fill="none" stroke="#1e9e6a" stroke-width="30" stroke-linecap="round"/>')
    b.append('<path class="dash" d="M420 520C560 430 760 500 860 440S900 390 1000 372" fill="none" stroke="#faf7f2" stroke-width="4" stroke-dasharray="16 18"/>')
    b += [f'<g class="sway">{leaf(1000, 226, 2.05, RED)}</g>',
          f'<path fill="#faf7f2" d="M1000 160L1070 222H1053V276H947V222H930Z"/>', r(984, 236, 32, 40, "#0f7a52"),
          '<path d="M1000 276C978 316 1022 340 1000 374" fill="none" stroke="#1e9e6a" stroke-width="16" stroke-linecap="round"/>']
    case = r(770, 398, 60, 46, RED) + r(770, 414, 60, 6, "#7c1d1d") + r(788, 388, 24, 5, INK) + r(788, 388, 5, 12, INK) + r(807, 388, 5, 12, INK)
    b += [f'<g class="walk">{mascot(718, 446, 18)}{case}</g>']
    b += [f'<g class="fall f{i}">{leaf(x, y, .13, c)}</g>' for i, (x, y, c) in enumerate(((700,120,RED),(800,70,CORAL),(1200,150,RED),(1225,300,CORAL)))]
    b += [text("Landly", 62, 138, 104, RED), text("A gentler welcome to Canada.", 66, 200, 34, INK, "body"),
          text("Your first 90 days, organized.", 66, 244, 34, INK, "body"),
          text("English and French", 66, 312, 27, "#0b6343", "body"), text("Next.js, React, TypeScript, Tailwind", 66, 350, 27, "#0b6343", "body")]
    svg("landly", W, Hh, "Landly: a gentler welcome to Canada. Your first 90 days, organized. English and French. Next.js, React, TypeScript, Tailwind.", "".join(b),
      ".dash{animation:d 2s linear infinite}@keyframes d{to{stroke-dashoffset:-68}}.walk{animation:wk .9s ease-in-out infinite}@keyframes wk{50%{transform:translateY(-7px)}}"
      ".sway{transform-origin:1000px 350px;animation:sw 5s ease-in-out infinite}@keyframes sw{0%,100%{transform:rotate(-1.5deg)}50%{transform:rotate(1.5deg)}}"
      ".fall{animation:fa 5s ease-in-out infinite}.f1{animation-delay:-2s}.f2{animation-delay:-3s}.f3{animation-delay:-1s}@keyframes fa{50%{transform:translate(-16px,26px)}}", 24)

# ------------------------------------------------------------------ small cards, 620 x 480
def card(name, bg, title, tech, ink, scene, css=""):
    svg(name, 620, 480, f"{title}. {tech}.", r(0, 0, 620, 480, bg) + scene + text(title, 36, 78, 52, ink) + text(tech, 38, 120, 29, ink, "body"), css, 24)

def records():
    b = r(0, 400, 620, 80, "#1b3f78")
    for i, x in enumerate((330, 460)):   # filing cabinets
        b += r(x, 190 + i*50, 116, 215 - i*50, "#dfe8f2") + r(x+100, 190 + i*50, 16, 215 - i*50, "#a9bdd6")
        for j in range(3 - i):
            y = 202 + i*50 + j*66
            b += r(x+10, y, 82, 54, "#f7fafc") + r(x+34, y+22, 34, 8, "#2f63b0")
    b += f'<g class="dr">{r(340, 236, 60, 34, SUN)}{r(366, 226, 60, 40, CORAL)}{r(330, 262, 104, 62, "#f7fafc")}{r(330, 316, 104, 8, "#a9bdd6")}{r(362, 288, 40, 9, "#2f63b0")}</g>'
    u = 28; x = 170; y = 402; Y = y - 5*u
    cap = r(x-2.1*u, Y+4, 4.2*u, 16, INK) + r(x-u, Y+20, 2*u, 16, DEEP) + r(x+1.75*u, Y+12, 5, 34, SUN) + r(x+1.75*u-4, Y+42, 13, 13, SUN)
    b += mascot(x, y, u, hat=cap, cls="bob")
    card("records", "#2f63b0", "Academic Records", "C#, ASP.NET Core, SQL Server", CREAM, b, ".dr{animation:dr 4s ease-in-out infinite}@keyframes dr{0%,20%,80%,100%{transform:none}40%,60%{transform:translateY(-9px)}}")

def buddy():
    b = r(0, 404, 620, 76, "#8c2f2b")
    b += mascot(150, 404, 28, cls="bob") + mascot(470, 404, 28, CREAM, "#e3c795", cls="bob b2")
    b += r(214, 336, 192, 16, INK) + r(232, 352, 14, 52, INK) + r(374, 352, 14, 52, INK)
    b += f'<path d="M310 334V292C290 278 262 278 246 286V326C266 320 290 320 310 334Z" fill="{CREAM}"/><path d="M310 334V292C330 278 358 278 374 286V326C354 320 330 320 310 334Z" fill="#ffe0b0"/>'
    b += f'<g class="b1">{r(196, 176, 92, 50, INK)}{r(212, 226, 14, 12, INK)}' + "".join(r(214+i*22, 196, 11, 11, MINT) for i in range(3)) + '</g>'
    b += f'<g class="b3">{r(332, 198, 92, 50, CREAM)}{r(396, 248, 14, 12, CREAM)}<path d="M356 222L371 236L402 208" fill="none" stroke="{CORAL}" stroke-width="9"/></g>'
    card("study-buddy", CORAL, "Find a Study Buddy", "HTML, CSS, JavaScript, Python", INK, b, ".b2 .hat{animation-delay:-1.2s}.b1,.b3{animation:p 5s infinite}.b3{animation-delay:.6s}@keyframes p{0%,70%,100%{transform:none}8%{transform:translateY(-10px)}16%{transform:none}}")

def todo():
    b = r(0, 404, 620, 76, "#e0a92f"); css = ""
    for i, (w, c) in enumerate(((190, CORAL), (150, "#2f63b0"), (170, MINTD))):
        y = 172 + i*78
        b += r(268, y+6, 322, 62, "#d49a24") + r(262, y, 322, 62, CREAM) + r(278, y+14, 34, 34, INK) + r(283, y+19, 24, 24, CREAM)
        b += r(330, y+25, w, 12, INK) + r(556, y+14, 14, 34, c)
        b += f'<path class="t{i}" pathLength="1" d="M284 {y+29}L294 {y+40}L314 {y+12}" fill="none" stroke="{MINTD}" stroke-width="9" stroke-dasharray="1.01 2"/>'
        s = 12 + i*18
        css += f".t{i}{{animation:t{i} 6s infinite}}@keyframes t{i}{{0%,{s}%{{stroke-dashoffset:1.01}}{s+5}%,94%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:1.01}}}}"
    # big pencil held by the mascot
    pencil = f'<g transform="translate(280 262) rotate(220)">{r(-9,-120,18,110,CORAL)}{r(-9,-134,18,14,"#f5b5a6")}<path d="M-9 -10H9L0 14Z" fill="{CREAM}"/><path d="M-3.500 5H3.500L0 14Z" fill="{INK}"/></g>'
    b += mascot(130, 404, 28, cls="bob", c="#4fae80", d="#33855d") + f'<g class="pen">{pencil}</g>'
    card("todo", SUN, "Smart To-Do List", "JavaScript, local storage", INK, b, css + ".pen{animation:pn .7s ease-in-out infinite}@keyframes pn{50%{transform:translate(4px,-6px)}}")

def staff():
    b = ""; css = ""
    hats = [None, "cap", "bow", "top", "party", "crown"]
    tone = [(MINT, MINTD), (CORAL, "#c4452a"), (SUN, "#d9a632"), (CREAM, "#d9c199"), ("#8db8f0", "#5b8bcb"), ("#f5a9b8", "#cf7488")]
    for i in range(6):
        cx, y0 = 122 + (i % 3)*188, 156 + (i//3)*156; u = 17; gy = y0 + 118; c, d = tone[i]; Y = gy - 5*u; g = r(cx-78, y0, 156, 138, INK if (i + i//3) % 2 == 0 else "#0f3f3c")
        h = {None: None, "cap": r(cx-24, Y+3, 48, 16, c)+r(cx+10, Y+13, 34, 7, d), "bow": r(cx-26, Y+2, 18, 18, c)+r(cx+8, Y+2, 18, 18, c)+r(cx-8, Y+7, 16, 9, d),
             "top": r(cx-17, Y-10, 34, 24, c)+r(cx-28, Y+13, 56, 7, d), "party": f'<path d="M{cx} {Y-14}L{cx+19} {Y+19}H{cx-19}Z" fill="{c}"/>'+r(cx-5, Y-19, 10, 10, d),
             "crown": f'<path d="M{cx-25} {Y+19}V{Y-4}L{cx-12} {Y+7}L{cx} {Y-9}L{cx+12} {Y+7}L{cx+25} {Y-4}V{Y+19}Z" fill="{c}"/>'}[hats[i]]
        b += g + mascot(cx, gy, u, c, d, h, f"bob m{i}"); css += f".m{i} .hat{{animation-delay:-{i*.7:.1f}s}}.m{i} .eyes{{animation-delay:-{i*1.1:.1f}s}}"
    card("employees", "#1f7a6d", "Employee Manager", "Python, SQLite, command line", CREAM, b, css)

# ------------------------------------------------------------------ toolbox: a shelf of crates
def tools():
    W, Hh = 1280, 420; b = r(0, 0, W, Hh, TEAL) + r(0, 372, W, 48, DEEP); css = ""
    rows = [[("JavaScript",SUN,INK),("TypeScript","#2f63b0",CREAM),("HTML",CORAL,INK),("CSS",MINT,INK),("SQL",CREAM,INK)],
            [("React","#8db8f0",INK),("Next.js",CREAM,INK),("Tailwind",MINT,INK),("Bootstrap","#f5a9b8",INK)],
            [("Python",MINT,INK),("C#",CORAL,INK),("ASP.NET Core",SUN,INK)]]
    f = FONTS["pixel"]; gs, cm = f.getGlyphSet(), f.getBestCmap()
    k = 0
    for ri, row in enumerate(rows):
        x = 40 + (0, 34, 96)[ri]; y = 372 - 82*(ri+1)
        for s, c, ink in row:
            tw = sum(gs[cm[ord(ch)]].width for ch in s) * 40 / f["head"].unitsPerEm; w = round(tw + 58)
            b += f'<g class="k k{k}">{r(x, y, w-4, 80, c)}{r(x, y+70, w-4, 10, "#000", "opacity=\".18\"")}{r(x, y, w-4, 6, "#fff", "opacity=\".35\"")}{text(s, x+(w-4)/2, y+52, 40, ink, anchor="middle")}</g>'
            x += w; k += 1
    b += text("What I build with", 40, 82, 52, CREAM)
    b += mascot(1150, 372, 32, cls="bob")
    svg("toolbox", W, Hh, "What I build with: " + ", ".join(s for row in rows for s, _, _ in row) + ".", b, css, 24)

def link():
    b = r(0, 0, 620, 130, CORAL) + r(0, 118, 620, 12, "#c4452a") + mascot(78, 108, 17, cls="bob") + text("Say hi on LinkedIn", 146, 80, 48, INK)
    svg("linkedin", 620, 130, "Say hi on LinkedIn", b, "", 20)
    b = r(0, 0, 620, 130, MINT) + r(0, 118, 620, 12, MINTD) + mascot(78, 108, 17, INK, DEEP, cls="bob", eye=CREAM) + text("See all my projects", 142, 78, 43, INK)
    svg("repos", 620, 130, "See all my projects", b, "", 20)

for fn in (hero, landly, records, buddy, todo, staff, tools, link): fn()
