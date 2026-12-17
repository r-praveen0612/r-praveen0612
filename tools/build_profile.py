"""
build_profile.py - rebuilds the animated SVG graphics of the GitHub profile README.

WHAT IT DOES
  Reads   tools/profile_config.json   (all the words: name, timeline, tools, project cards)
  and     tools/pixel_grid.json       (the 64 x 64 pixel portrait made from my photo)
  Writes  assets/*.svg                (10 files: banner, timeline, tools, 2 cards; dark + light)

HOW TO RUN (from the repository folder C:\\GitHub\\r-praveen0612)
  python tools\\build_profile.py           -> rebuild all graphics
  python tools\\build_profile.py --check   -> only check the settings file, write nothing

NEEDS
  Python 3.8 or newer. Standard library only (json, html, random, os, sys): nothing to install.

DESIGN NOTES
  - Animations are CSS keyframes inside each SVG. GitHub shows SVG images as pictures,
    so scripts would not run, but CSS animation does.
  - Every element is visible in its resting state; animation only adds movement.
    A viewer that does not animate still shows the full content.
  - People who set "reduce motion" on their computer get a still image
    (the @media (prefers-reduced-motion) rule).
  - random.seed(7) makes the "twinkle" pixels identical on every run, so a rebuild
    with unchanged settings gives byte-identical files (git then sees no change).
"""
import json, random, html, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))          # .../tools
REPO = os.path.dirname(HERE)                                # repository folder
ASSETS = os.path.join(REPO, 'assets')

def load(name):
    try:
        with open(os.path.join(HERE, name), encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f'ERROR:   cannot read {name}: {e.msg} at line {e.lineno}, column {e.colno}.')
        print('         Usually a missing or extra comma, quote or bracket on that line or the line before.')
        sys.exit(1)

def write(name, text):
    # UTF-8 and Unix line endings on every computer (Windows would otherwise use cp1252/CRLF)
    with open(os.path.join(ASSETS, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)

# ---------------------------------------------------------------- colours ----
# "Temper" palette: steel oxidation tints from straw to blue.
RAMP = ['#1B2A4A','#2F4E96','#5A5FB8','#8A5FA8','#B0683F','#D59A3E','#EFCB72','#FFF0C4']
T = {
 'dark': dict(bg='#14161A',stroke='#262A31',text='#E8E4DC',sub='#B9B4AA',muted='#8E8A82',mono='#E2C25A',
              blue='#8FB4E8',bronze='#E0A060',violet='#B6A3F0',green='#7CC58F',straw='#E2C25A',
              panel='#1B1E24',pstroke='#2C3038',sub_fill='#3A3E45',sub_top='#565B63',nozzle='#80868F',nozzle2='#6B7079'),
 'light': dict(bg='#FAF8F4',stroke='#E4DED3',text='#1C1F24',sub='#4A4F57',muted='#5F636A',mono='#8A4B12',
               blue='#1F4E8C',bronze='#8A4B12',violet='#4B3F8F',green='#2E6B3F',straw='#B08A1E',
               panel='#FFFFFF',pstroke='#E4DED3',sub_fill='#C9CDD3',sub_top='#A9AEB6',nozzle='#7A8089',nozzle2='#5E636B'),
}
COLOURS = ['blue','bronze','green','violet','straw','muted']
TYPES = {'feat':'blue','grad':'green','pub':'violet','lead':'bronze','award':'straw','init':'muted'}
ICONS = ['mesh','code','git','scope','polish','vickers','sem','xrd']
SCHEMATICS = ['heater','bead']

SANS = "'Segoe UI',Helvetica,Arial,sans-serif"; MONO = "Consolas,Menlo,'DejaVu Sans Mono',monospace"; SERIF = "Georgia,'Times New Roman',serif"
RM = "@media (prefers-reduced-motion: reduce){*{animation:none!important}.rmhide{display:none}}"
esc = lambda s: html.escape(s, quote=False)
ZWSP = '\u200b'   # zero-width space: keeps the timeline columns aligned when there is no HEAD tag

# ------------------------------------------------------------ check config ----
def check(cfg):
    """Returns (errors, warnings). Errors stop the build; warnings only print."""
    E, W = [], []
    b = cfg.get('banner', {})
    if not b.get('name'): E.append('banner.name is empty')
    if len(b.get('name','')) > 22: W.append('banner.name is longer than 22 characters: it may run into the deposition drawing')
    if len(b.get('tagline', [])) != 2: E.append('banner.tagline must have exactly 2 lines')
    for s in b.get('tagline', []):
        if len(s) > 58: W.append(f'banner.tagline line too long (>58 chars): "{s}"')
    if len(b.get('terminal', [])) != 3: E.append('banner.terminal must have exactly 3 [command, answer] pairs')
    for p in b.get('terminal', []):
        if len(p) != 2: E.append(f'banner.terminal entry must be [command, answer]: {p}')
        elif len(p[0]) + len(p[1]) + 2 > 56: W.append(f'banner.terminal line too long (>56 chars): "{p[0]}  {p[1]}"')
    tl = cfg.get('timeline', [])
    if not 1 <= len(tl) <= 16: E.append('timeline must have 1 to 16 entries')
    if sum(1 for e in tl if e.get('head')) > 1: E.append('only one timeline entry may have "head": true')
    for e in tl:
        if e.get('type') not in TYPES: E.append(f'timeline type "{e.get("type")}" not one of {list(TYPES)}')
        if not e.get('date') or not e.get('text'): E.append(f'timeline entry needs date and text: {e}')
        n = len(e.get('text','')) + (14 if e.get('head') else 0)
        if n > 100: W.append(f'timeline text may be too long (>100 chars): "{e.get("text")}"')
    tools = cfg.get('tools', [])
    if len(tools) != 8: E.append('tools must have exactly 8 entries (2 rows of 4)')
    for x in tools:
        if x.get('icon') not in ICONS: E.append(f'tools icon "{x.get("icon")}" not one of {ICONS}')
        if x.get('colour') not in COLOURS: E.append(f'tools colour "{x.get("colour")}" not one of {COLOURS}')
        if len(x.get('name','')) > 20: W.append(f'tool name too long for its tile (>20 chars): "{x.get("name")}"')
        if len(x.get('level','')) > 22: W.append(f'tool level too long (>22 chars): "{x.get("level")}"')
    for key, c in cfg.get('cards', {}).items():
        if not key.replace('-','').replace('_','').isalnum(): E.append(f'card key "{key}" must be letters, digits, - or _ only')
        if c.get('accent') not in COLOURS: E.append(f'card {key}: accent "{c.get("accent")}" not one of {COLOURS}')
        if c.get('schematic') not in SCHEMATICS: E.append(f'card {key}: schematic must be one of {SCHEMATICS}')
        if len(c.get('title','')) > 40: W.append(f'card {key}: title too long (>40 chars)')
        if len(c.get('sub','')) > 70: W.append(f'card {key}: sub line too long (>70 chars)')
        if not 1 <= len(c.get('body', [])) <= 4: E.append(f'card {key}: body must have 1 to 4 lines')
        for s in c.get('body', []):
            if len(s) > 44: W.append(f'card {key}: body line too long (>44 chars, would hit the drawing): "{s}"')
        chips = c.get('chips', [])
        if not 1 <= len(chips) <= 3: E.append(f'card {key}: chips must have 1 to 3 entries')
        width = 28
        for ch in chips:
            if len(ch) != 2 or ch[1] not in COLOURS: E.append(f'card {key}: chip must be [text, colour]: {ch}')
            else: width += len(ch[0]) * 7.4 + 22 + 8
        if width > 580: W.append(f'card {key}: chips too wide together; shorten the chip texts')
    return E, W

# ---------------------------------------------------------- pixel portrait ----
def pixel_portrait(grid, x0, y0, cell, loop=16):
    N = len(grid); out = []; css = []
    css.append("@keyframes rv{0%{opacity:0}3%{opacity:1}90%{opacity:1}95%,100%{opacity:0}}")
    css.append(f".pr{{animation:rv {loop}s linear infinite both}}")
    for r in range(N):                                   # one <g> per row, rows fade in top to bottom
        runs = []; k = 0
        while k < N:
            v = grid[r][k]
            if v < 0: k += 1; continue                   # -1 = background, not drawn
            s = k
            while k < N and grid[r][k] == v: k += 1
            runs.append((s, k - s, v))                   # merge equal neighbours into one rectangle
        if not runs: continue
        d = r * 0.045
        rects = "".join(f'<rect x="{x0+s*cell:.1f}" y="{y0+r*cell:.1f}" width="{n*cell+0.3:.1f}" height="{cell+0.3:.1f}" fill="{RAMP[v]}"/>' for s, n, v in runs)
        out.append(f'<g class="pr" style="animation-delay:{d:.3f}s">{rects}</g>')
    cand = [(r, k) for r in range(N) for k in range(N) if grid[r][k] >= 5]   # bright cells twinkle
    tw = random.sample(cand, min(36, len(cand)))
    css.append("@keyframes tw{0%,100%{opacity:0}50%{opacity:.85}}")
    for (r, k) in tw:
        out.append(f'<rect class="rmhide" x="{x0+k*cell:.1f}" y="{y0+r*cell:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="#FFF8E1" style="opacity:0;animation:tw {2.2+random.random()*2.5:.2f}s ease-in-out {3+random.random()*6:.2f}s infinite"/>')
    H = N * cell                                         # scan line sweeping down
    css.append(f"@keyframes scan{{0%{{transform:translateY(0);opacity:.95}}18%{{transform:translateY({H:.0f}px);opacity:.95}}19%,100%{{transform:translateY({H:.0f}px);opacity:0}}}}")
    out.append(f'<g class="rmhide" style="animation:scan {loop}s linear infinite"><rect x="{x0-6}" y="{y0-2}" width="{N*cell+12:.0f}" height="2.5" rx="1.2" fill="#FFE9A8"/><rect x="{x0-6}" y="{y0-8}" width="{N*cell+12:.0f}" height="14" fill="#FFD27A" opacity=".18"/></g>')
    return "\n".join(out), "".join(css)

# ------------------------------------------------- deposition (banner right) ----
def deposition(t, L0, R0, sub_y, lh=14, n=8, period=10):
    cols = ['#E2C25A','#D9A441','#E0A060','#B86A3C','#9B6BC2','#7A6FD0','#5E8FD8','#8FB4E8']
    css = []; layers = []
    for i in range(n):                                   # each layer grows left->right, then right->left
        y = sub_y - (i+1)*lh; a = i*10; b = (i+1)*10; o = 'left' if i % 2 == 0 else 'right'
        css.append(f"@keyframes g{i}{{0%,{a}%{{transform:scaleX(0)}}{b}%,94%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}.l{i}{{transform-box:fill-box;transform-origin:{o} center;animation:g{i} {period}s linear infinite}}")
        layers.append(f'<rect class="l{i}" x="{L0}" y="{y}" width="{R0-L0}" height="{lh-2}" rx="2" fill="{cols[i]}"/>')
    kf = []                                              # nozzle + melt pool follow the layer front
    for i in range(n):
        y = sub_y - (i+1)*lh + (lh-2)/2; xs, xe = (L0, R0) if i % 2 == 0 else (R0, L0)
        kf.append(f"{i*10}%{{transform:translate({xs}px,{y}px)}}"); kf.append(f"{(i+1)*10-0.01:.2f}%{{transform:translate({xe}px,{y}px)}}")
    yl = sub_y - n*lh + (lh-2)/2
    kf.append(f"94%{{transform:translate({R0 if (n-1)%2==0 else L0}px,{yl}px);opacity:1}}97%,100%{{transform:translate({L0}px,{sub_y-lh+(lh-2)/2}px);opacity:0}}")
    css.append("@keyframes spot{" + "".join(kf) + f"}}.spot{{animation:spot {period}s linear infinite}}")
    g = f'''<rect x="{L0-24}" y="{sub_y}" width="{R0-L0+48}" height="22" rx="3" fill="{t['sub_fill']}"/><rect x="{L0-24}" y="{sub_y}" width="{R0-L0+48}" height="3" fill="{t['sub_top']}"/>
{"".join(layers)}
<g class="spot rmhide" transform="translate({L0},{sub_y-lh+(lh-2)/2})"><circle r="20" fill="url(#glow)"/><circle r="3.5" fill="#FFF6D8"/><path d="M-8,-56 L8,-56 L4,-13 L-4,-13 Z" fill="{t['nozzle2']}"/><rect x="-13" y="-70" width="26" height="14" rx="3" fill="{t['nozzle']}"/></g>
<text x="{L0-24}" y="{sub_y+38}" style="font:400 11px {SANS};fill:{t['muted']}">schematic · not data</text>'''
    return g, "".join(css)

DEFS = '''<defs><linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="#E2C25A"/><stop offset=".35" stop-color="#E0A060"/><stop offset=".65" stop-color="#9B6BC2"/><stop offset="1" stop-color="#8FB4E8"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#FFF6D8"/><stop offset=".35" stop-color="#FFD27A"/><stop offset="1" stop-color="#FFD27A" stop-opacity="0"/></radialGradient></defs>'''

# ------------------------------------------------------------------ banner ----
def banner(theme, cfg, grid):
    t = T[theme]; W, H = 1200, 360; b = cfg['banner']
    pp, pcss = pixel_portrait(grid, 44, 40, 4.4)
    dep, dcss = deposition(t, 990, 1150, 300)
    lines = [tuple(p) for p in b['terminal']]
    tcss = ["@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:blink 1s steps(1) infinite}"]
    tl = []; clips = []; start = 1.0; loop = 16
    for i, (p, c) in enumerate(lines):                    # "typing": a clip box widens in character steps
        s = f"{p}  {c}"; n = len(s); w = n*10.4 + 20; dur = 0.035*n
        a = start/loop*100; bb = (start+dur)/loop*100
        tcss.append(f"@keyframes ty{i}{{0%,{a:.2f}%{{transform:scaleX(0);animation-timing-function:steps({n},end)}}{bb:.2f}%,96%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}#c{i} rect{{transform-box:fill-box;transform-origin:left center;animation:ty{i} {loop}s linear infinite}}")
        y = 252 + i*30
        clips.append(f'<clipPath id="c{i}"><rect x="372" y="{y-20}" width="{w:.0f}" height="28"/></clipPath>')
        tl.append(f'<g clip-path="url(#c{i})"><text x="372" y="{y}" style="font:400 17px {MONO}"><tspan fill="{t["mono"]}">{esc(p)}</tspan><tspan fill="{t["sub"]}">  {esc(c)}</tspan></text></g>')
        start += dur + 0.5
    curx = 372 + len(f"{lines[-1][0]}  {lines[-1][1]}")*9.5 + 6
    desc = (f"{b['tagline'][0].replace(' · ', ', ')}, {b['tagline'][1].replace(' · ', ', ')}. "
            "Pixel portrait made from my own photo in steel temper-tint colours, and a schematic of layer-by-layer laser deposition (decoration, not data).")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">{esc(b['name'])}</title>
<desc id="d">{esc(desc)}</desc>
<style>{pcss}{dcss}{"".join(tcss)}{RM}</style>{DEFS}<defs>{"".join(clips)}</defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="{t['bg']}" stroke="{t['stroke']}"/>
{pp}
<text x="372" y="112" style="font:600 52px {SERIF};fill:{t['text']}">{esc(b['name'])}</text>
<rect x="372" y="130" width="440" height="3" rx="1.5" fill="url(#rule)"/>
<text x="372" y="172" style="font:400 20px {SANS};fill:{t['sub']}">{esc(b['tagline'][0])}</text>
<text x="372" y="200" style="font:400 20px {SANS};fill:{t['sub']}">{esc(b['tagline'][1])}</text>
{"".join(tl)}
<rect class="cur rmhide" x="{curx:.0f}" y="{252+2*30-15}" width="9" height="19" fill="{t['mono']}"/>
{dep}
</svg>'''
    write(f'banner-{theme}.svg', svg)

# ---------------------------------------------------------------- timeline ----
def timeline(theme, cfg):
    t = T[theme]
    E = [(e['date'], e['type'], e['text'], bool(e.get('head'))) for e in cfg['timeline']]
    tc = {k: t[v] for k, v in TYPES.items()}
    W = 1200; top = 78; sp = 31; H = top + len(E)*sp + 46
    css = ["@keyframes in{0%{opacity:0;transform:translateX(-12px)}100%{opacity:1;transform:translateX(0)}}.ln{animation:in .45s ease-out backwards}",
           "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:blink 1s steps(1) infinite}",
           f"@keyframes grow{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}.gl{{transform-box:fill-box;transform-origin:top;animation:grow {len(E)*0.28:.2f}s linear .3s both}}"]
    rows = []
    for i, (d, ty, msg, head) in enumerate(E):
        y = top + i*sp
        h = f'<tspan fill="{t["straw"]}" font-weight="700">(HEAD → now) </tspan>' if head else ZWSP
        rows.append(f'<g class="ln" style="animation-delay:{0.3+i*0.28:.2f}s"><circle cx="44" cy="{y-5}" r="6" fill="{t["bg"]}" stroke="{tc[ty]}" stroke-width="3"/>'
                    f'<text x="70" y="{y}" style="font:400 15px {MONO}"><tspan fill="{t["muted"]}">{esc(d)}</tspan><tspan x="160" fill="{tc[ty]}" font-weight="700">{ty}:</tspan><tspan x="242">{h}</tspan><tspan fill="{t["text"]}">{esc(msg)}</tspan></text></g>')
    yl = top + len(E)*sp
    aria = "Milestones as a git log, newest first: " + "; ".join(f"{d} {msg}" for d, _, msg, _ in E)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(aria)}">
<style>{"".join(css)}{RM}</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{t['bg']}" stroke="{t['stroke']}"/>
<rect x=".5" y=".5" width="{W-1}" height="38" rx="14" fill="{t['panel']}"/><rect x=".5" y="24" width="{W-1}" height="15" fill="{t['panel']}"/>
<circle cx="24" cy="19" r="6" fill="#E2C25A"/><circle cx="44" cy="19" r="6" fill="#E0A060"/><circle cx="64" cy="19" r="6" fill="#8FB4E8"/>
<text x="90" y="24" style="font:400 14px {MONO};fill:{t['muted']}">praveen@materials:~$ git log --graph --oneline --date=short</text>
<rect class="gl" x="42.5" y="{top-5}" width="3" height="{(len(E)-1)*sp}" fill="{t['pstroke']}"/>
{"".join(rows)}
<g class="ln" style="animation-delay:{0.3+len(E)*0.28:.2f}s"><text x="30" y="{yl+8}" style="font:400 15px {MONO};fill:{t['mono']}">praveen@materials:~$</text><rect class="cur rmhide" x="222" y="{yl-7}" width="9" height="18" fill="{t['mono']}"/></g>
</svg>'''
    write(f'timeline-{theme}.svg', svg)

# ------------------------------------------------------------------- icons ----
def icon(kind, c, ox, oy):
    s = f'stroke="{c}" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    g = f'<g transform="translate({ox},{oy})">'
    if kind == 'mesh':      # finite-element mesh, nodes pulse
        pts = [(4,4),(24,4),(44,4),(4,24),(24,24),(44,24),(4,44),(24,44),(44,44)]
        b = f'<path {s} d="M4 4H44V44H4Z M4 24H44 M24 4V44 M4 4L24 24L44 44 M24 4L44 24 M4 24L24 44"/>'
        b += "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{c}" style="animation:pulse 3s ease-in-out {i*0.25:.2f}s infinite"/>' for i, (x, y) in enumerate(pts))
    elif kind == 'code':    # braces with blinking cursor
        b = f'<path {s} d="M16 8C10 8 12 18 6 24C12 30 10 40 16 40 M32 8C38 8 36 18 42 24C36 30 38 40 32 40"/><rect x="21" y="30" width="8" height="2.6" fill="{c}" style="animation:blink 1s steps(1) infinite"/>'
    elif kind == 'git':     # branch and merge
        b = f'<path {s} d="M14 10V38 M14 26C14 18 34 22 34 14"/><circle {s} cx="14" cy="8" r="4"/><circle {s} cx="14" cy="40" r="4"/><circle cx="34" cy="12" r="4" fill="{c}" style="animation:pulse 2.4s ease-in-out infinite"/>'
    elif kind == 'scope':   # optical microscope
        b = f'<path {s} d="M8 44H40 M16 44V36H34 M30 36V20 M20 8L28 28 M18 6L24 4 M24 30H38 M30 20L34 18"/><circle {s} cx="30" cy="20" r="3"/>'
    elif kind == 'polish':  # polishing wheel
        b = f'<ellipse {s} cx="24" cy="30" rx="20" ry="10"/><ellipse {s} cx="24" cy="30" rx="6" ry="3"/><rect x="28" y="20" width="10" height="7" rx="1.5" fill="{c}"/><path {s} d="M24 30L42 30" style="transform-origin:24px 30px;animation:spin 2.2s linear infinite"/>'
    elif kind == 'vickers': # diamond indenter pressing
        b = f'<path {s} d="M6 40H42"/><path d="M24 44L18 40H30Z" fill="{c}" opacity=".5"/><g style="animation:press 2.6s ease-in-out infinite"><path {s} d="M16 6H32V14H28L24 26L20 14H16Z"/></g>'
    elif kind == 'sem':     # electron column and beam
        b = f'<path {s} d="M18 4H30V10H18Z M24 10V30 M8 40L40 30"/><path d="M21 12L27 12L24 30Z" fill="{c}" opacity=".35" style="animation:flick 1.6s ease-in-out infinite"/><path {s} stroke-dasharray="3 4" d="M10 22C16 16 32 16 38 22 M6 30C14 22 34 22 42 30"/>'
    elif kind == 'xrd':     # diffraction pattern drawing itself
        b = f'<path {s} d="M6 6V42H44"/><path {s} d="M8 40H14L16 30L18 40H22L25 12L28 40H33L35 26L37 40H42" stroke-dasharray="120" style="animation:draw 3.5s ease-in-out infinite"/>'
    return g + b + '</g>'

def tools(theme, cfg):
    t = T[theme]
    items = [(x['icon'], x['name'], x['level'], t[x['colour']]) for x in cfg['tools']]
    cw, ch, gap, per = 278, 104, 16, 4; W = per*cw + (per+1)*gap; H = 2*ch + 3*gap + 30
    css = ["@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}", "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}",
           "@keyframes spin{to{transform:rotate(360deg)}}", "@keyframes press{0%,100%{transform:translateY(0)}45%,55%{transform:translateY(12px)}}",
           "@keyframes flick{0%,100%{opacity:.15}50%{opacity:.55}}", "@keyframes draw{0%{stroke-dashoffset:120}55%,100%{stroke-dashoffset:0}}",
           "@keyframes up{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}.tile{animation:up .5s ease-out backwards}"]
    out = []
    for i, (k, name, lvl, c) in enumerate(items):
        r, ci = divmod(i, per); x = gap + ci*(cw+gap); y = gap + r*(ch+gap)
        out.append(f'<g class="tile" style="animation-delay:{0.15*i:.2f}s"><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="12" fill="{t["panel"]}" stroke="{t["pstroke"]}"/><rect x="{x}" y="{y+14}" width="4" height="{ch-28}" rx="2" fill="{c}"/>'
                   f'{icon(k,c,x+20,y+28)}<text x="{x+84}" y="{y+46}" style="font:600 17px {SANS};fill:{t["text"]}">{esc(name)}</text><text x="{x+84}" y="{y+70}" style="font:400 13px {MONO};fill:{t["sub"]}">{esc(lvl)}</text></g>')
    aria = "Tools and level: " + "; ".join(f"{x['name']} {x['level']}" for x in cfg['tools'])
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(aria)}">
<style>{"".join(css)}{RM}</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{t['bg']}" stroke="{t['stroke']}"/>
{"".join(out)}
<text x="{gap+4}" y="{H-12}" style="font:400 13px {SANS};fill:{t['muted']}">{esc(cfg['tools_legend'])}</text>
</svg>'''
    write(f'tools-{theme}.svg', svg)

# ------------------------------------------------------------------- cards ----
def chip(x, y, txt, c):
    w = len(txt)*7.4 + 22
    return f'<rect x="{x}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".6"/><text x="{x+11}" y="{y+16.5}" style="font:600 12px {SANS};fill:{c}">{esc(txt)}</text>', w

def schematic_bead(t):
    css = ["@keyframes bead{0%{transform:scaleY(0)}30%,85%{transform:scaleY(1)}100%{transform:scaleY(0)}}.bead{transform-box:fill-box;transform-origin:bottom;animation:bead 6s ease-in-out infinite}",
           "@keyframes dim{0%,30%{opacity:0}40%,85%{opacity:1}100%{opacity:0}}.dim{animation:dim 6s ease-in-out infinite}"]
    sx, sy = 430, 128
    sch = f'''<rect x="{sx-20}" y="{sy}" width="160" height="44" fill="{t['sub_fill']}"/>
<path class="bead" d="M{sx+12} {sy}C{sx+20} {sy-46} {sx+100} {sy-46} {sx+108} {sy}Z" fill="#D59A3E"/>
<path d="M{sx+12} {sy}C{sx+24} {sy+22} {sx+96} {sy+22} {sx+108} {sy}Z" fill="#B0683F" opacity=".85"/>
<g class="dim rmhide" style="font:600 12px {MONO};fill:{t['text']}"><path d="M{sx+12} {sy-56}H{sx+108}" stroke="{t['text']}" stroke-width="1.2"/><text x="{sx+54}" y="{sy-62}">W</text>
<path d="M{sx+126} {sy-34}V{sy}" stroke="{t['text']}" stroke-width="1.2"/><text x="{sx+132}" y="{sy-12}">H</text>
<path d="M{sx+126} {sy}V{sy+17}" stroke="{t['text']}" stroke-width="1.2"/><text x="{sx+132}" y="{sy+15}">D</text></g>
<text x="{sx-20}" y="{sy+60}" style="font:400 11px {SANS};fill:{t['muted']}">schematic · bead cross-section</text>'''
    return sch, css

def schematic_heater(t):
    css = ["@keyframes rise{0%{transform:translateY(0);opacity:0}30%{opacity:.9}100%{transform:translateY(-34px);opacity:0}}.hw{animation:rise 2.6s ease-out infinite}"]
    sx, sy = 430, 140
    waves = "".join(f'<path class="hw rmhide" style="animation-delay:{d}s" d="M{sx+x} {sy-4}c-6 -6 6 -10 0 -16 c-6 -6 6 -10 0 -16" stroke="#E0A060" stroke-width="2" fill="none" stroke-linecap="round"/>' for x, d in [(-6, 0), (128, 1.3)])
    lay = "".join(f'<rect x="{sx+30}" y="{sy-12*(i+1)}" width="60" height="10" rx="2" fill="{c}"/>' for i, c in enumerate(['#E2C25A','#E0A060','#B86A3C','#9B6BC2','#5E8FD8']))
    sch = f'''<rect x="{sx-20}" y="{sy}" width="160" height="22" rx="3" fill="{t['sub_fill']}"/><rect x="{sx-20}" y="{sy+22}" width="160" height="14" rx="3" fill="#B0683F" opacity=".8"/>
<text x="{sx-14}" y="{sy+33}" style="font:600 10px {SANS};fill:#FFF0C4">heater</text>{lay}{waves}
<text x="{sx-20}" y="{sy+52}" style="font:400 11px {SANS};fill:{t['muted']}">schematic · not data</text>'''
    return sch, css

def card(theme, key, c):
    t = T[theme]; W, H = 590, 260
    sch, css = (schematic_bead if c['schematic'] == 'bead' else schematic_heater)(t)
    body = c['body']
    rows = "".join(f'<text x="28" y="{108+i*22}" style="font:400 14px {SANS};fill:{t["sub"]}">{esc(b)}</text>' for i, b in enumerate(body))
    cx = 28; ch = []
    for txt, col in c['chips']:
        s, w = chip(cx, 222, txt, t[col]); ch.append(s); cx += w + 8
    note = f'<text x="28" y="{108+len(body)*22+4}" style="font:italic 400 12px {SANS};fill:{t["muted"]}">{esc(c["note"])}</text>' if c.get('note') else ''
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(c['title'] + ': ' + ' '.join(body) + ' Status: ' + c['chips'][0][0] + '.')}">
<style>{"".join(css)}{RM}</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{t['panel']}" stroke="{t['pstroke']}"/><rect x="0" y="18" width="5" height="{H-36}" rx="2.5" fill="{t[c['accent']]}"/>
<text x="28" y="44" style="font:700 20px {SANS};fill:{t['text']}">{esc(c['title'])}</text>
<text x="28" y="70" style="font:400 13px {SANS};fill:{t['muted']}">{esc(c['sub'])}</text>
{rows}{note}{sch}{"".join(ch)}
</svg>'''
    write(f'card-{key}-{theme}.svg', svg)

# -------------------------------------------------------------------- main ----
def main():
    try: sys.stdout.reconfigure(errors='replace')   # Windows consoles cannot show every character
    except Exception: pass
    cfg = load('profile_config.json'); grid = load('pixel_grid.json')
    errors, warnings = check(cfg)
    for w in warnings: print('WARNING:', w)
    for e in errors: print('ERROR:  ', e)
    if errors:
        print('Nothing written. Fix the errors in tools/profile_config.json and run again.'); sys.exit(1)
    if '--check' in sys.argv:
        print('Settings file OK (check only, nothing written).'); return
    os.makedirs(ASSETS, exist_ok=True)
    random.seed(7)
    for th in ('dark', 'light'):
        banner(th, cfg, grid); timeline(th, cfg); tools(th, cfg)
        for key, c in cfg['cards'].items(): card(th, key, c)
    print('Written to', ASSETS)
    for f in sorted(os.listdir(ASSETS)):
        if f.endswith('.svg'): print('  ', f, os.path.getsize(os.path.join(ASSETS, f)), 'bytes')
    print('Next: open README.md preview, then  git add -A ; git commit -m "..." ; git push')

if __name__ == '__main__':
    main()
