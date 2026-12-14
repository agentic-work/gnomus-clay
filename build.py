"""Builds the Gnomus Clay fonts. Every letter is drawn here, from nothing: no other font is read.

  python build.py

Each glyph is a skeleton: a few centre lines (straight lines, arcs, curves) written out below in font units.
The build rolls a thick round stroke along every centre line, the way a letter is made from a rope of clay,
and merges the ropes into one outline.

Gnomus Clay         the letters alone. Colour them with CSS.
Gnomus Clay Relief  the same letters as a colour font (COLR/CPAL): a shadow falling bottom right, a lit edge
                    top left, and the clay face on top.

It also writes skeletons.json: the centre lines of every character as SVG path data, which clay-write.js uses
to draw words stroke by stroke on a web page.

Needs: fonttools, brotli, skia-pathops.
"""
import math
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib import TTFont
import pathops

HERE = Path(__file__).parent
W = 150               # the thickness of the clay rope, in font units (1000 to the em)
MARK_W = 104          # the rope used for accents
SB = 34               # space left and right of every glyph
SHADOW = (22, -34)    # where the shadow layer sits
LIGHT = (-12, 18)     # where the lit edge sits
CLAY, CLAY_HI, CLAY_LO = '#97cfc4', '#c3e8df', '#5d9f93'
VERSION = '2.000'
COPYRIGHT = 'Copyright 2026 The Gnomus Clay Project Authors (https://github.com/agentic-work/gnomus-clay)'

H = W / 2
T, B = 700 - H, H           # centre lines of the top and bottom of a capital
X = 520 - H                 # ... of the top of a lowercase letter
A = 740 - H                 # ... of an ascender
D = -200 + H                # ... of a descender
M = (T + B) / 2             # the middle of a capital
BY, BRX, BRY = (X + B) / 2, 172, (X - B) / 2    # the lowercase bowl: centre height and radii


def arc(cx, cy, rx, ry, a0, a1):
    """An elliptical arc from angle a0 to a1 (degrees, anticlockwise positive), as ('C', ...) cubic segments."""
    n = max(1, math.ceil(abs(a1 - a0) / 90)); out = []
    for i in range(n):
        t0, t1 = math.radians(a0 + (a1 - a0) * i / n), math.radians(a0 + (a1 - a0) * (i + 1) / n)
        k = 4 / 3 * math.tan((t1 - t0) / 4)
        p0 = (cx + rx * math.cos(t0), cy + ry * math.sin(t0)); p3 = (cx + rx * math.cos(t1), cy + ry * math.sin(t1))
        c1 = (p0[0] - k * rx * math.sin(t0), p0[1] + k * ry * math.cos(t0)); c2 = (p3[0] + k * rx * math.sin(t1), p3[1] - k * ry * math.cos(t1))
        if i == 0: out.append(('S', *p0))          # S: line to the start if a path is open, else move there
        out.append(('C', *c1, *c2, *p3))
    return out


def ring(cx, cy, rx, ry): return [arc(cx, cy, rx, ry, 0, 360) + [('Z',)]]
def line(*pts): return [[('M', *pts[0])] + [('L', *p) for p in pts[1:]]]
def path(*cmds):
    out = []
    for c in cmds: out.extend(c if isinstance(c, list) else [c])
    return [out]
def dot(x, y, r=H * 1.12): return [[('DOT', x, y, r)]]
bowl = lambda x=0: ring(x + BRX, BY, BRX, BRY)
BW = BRX * 2
def arch(x, w, top=X): return path(('M', x, B), ('L', x, top - 170), arc(x + w / 2, top - 170, w / 2, 170, 180, 0), ('L', x + w, B))

G = {}   # glyph name -> list of strokes
G['A'] = line((0, B), (235, T), (470, B)) + line((92, 250), (378, 250))
G['B'] = line((0, B), (0, T)) + path(('M', 0, T), ('L', 190, T), arc(190, T - 128, 128, 128, 90, -90), ('L', 0, T - 256)) + path(('M', 0, T - 256), ('L', 215, T - 256), arc(215, B + (T - 256 - B) / 2, (T - 256 - B) / 2, (T - 256 - B) / 2, 90, -90), ('L', 0, B))
G['C'] = path(arc(255, M, 255, T - M, 48, 312))
G['D'] = path(('M', 0, B), ('L', 0, T), ('L', 150, T), arc(150, M, 270, T - M, 90, -90), ('L', 0, B))
G['E'] = line((370, T), (0, T), (0, B), (370, B)) + line((0, M), (310, M))
G['F'] = line((370, T), (0, T), (0, B)) + line((0, M), (300, M))
G['G'] = path(arc(255, M, 255, T - M, 48, 360), ('L', 290, M))
G['H'] = line((0, B), (0, T)) + line((430, B), (430, T)) + line((0, M), (430, M))
G['I'] = line((0, B), (0, T))
G['J'] = path(('M', 290, T), ('L', 290, B + 145), arc(145, B + 145, 145, 145, 0, -180))
G['K'] = line((0, B), (0, T)) + line((400, T), (0, 290)) + line((135, 395), (420, B))
G['L'] = line((0, T), (0, B), (335, B))
G['M'] = line((0, B), (0, T), (280, 215), (560, T), (560, B))
G['N'] = line((0, B), (0, T), (430, B), (430, T))
G['O'] = ring(268, M, 268, T - M)
G['P'] = line((0, B), (0, T)) + path(('M', 0, T), ('L', 205, T), arc(205, T - 148, 148, 148, 90, -90), ('L', 0, T - 296))
G['Q'] = G['O'] + line((325, 205), (545, 45))
G['R'] = G['P'] + line((195, T - 296), (400, B))
G['S'] = path(arc(182, T - 140, 182, 140, 28, 270), arc(182, B + 140, 182, 140, 90, -152))
G['T'] = line((0, T), (460, T)) + line((230, T), (230, B))
G['U'] = path(('M', 0, T), ('L', 0, B + 215), arc(215, B + 215, 215, 215, 180, 360), ('L', 430, T))
G['V'] = line((0, T), (230, B), (460, T))
G['W'] = line((0, T), (170, B), (340, 540), (510, B), (680, T))
G['X'] = line((0, T), (430, B)) + line((430, T), (0, B))
G['Y'] = line((0, T), (220, 330), (440, T)) + line((220, 330), (220, B))
G['Z'] = line((0, T), (415, T), (0, B), (415, B))

G['a'] = ring(BRX - 12, BY, BRX - 12, BRY) + line((BW + 22, X), (BW + 22, B))
G['b'] = line((0, A), (0, B)) + bowl()
G['c'] = path(arc(BRX, BY, BRX, BRY, 46, 314))
G['d'] = bowl() + line((BW, A), (BW, B))
G['e'] = path(('M', 0, BY), ('L', BW, BY), arc(BRX, BY, BRX, BRY, 0, 316))
G['f'] = path(('M', 95, B), ('L', 95, A - 105), arc(200, A - 105, 105, 105, 180, 62)) + line((0, X), (235, X))
G['g'] = bowl() + path(('M', BW, X), ('L', BW, 0), arc(BRX, 0, BRX, -D, 0, -150))
G['h'] = line((0, A), (0, B)) + arch(0, 330)
G['i'] = line((0, X), (0, B)) + dot(0, 668)
G['j'] = path(('M', 120, X), ('L', 120, D + 120), arc(0, D + 120, 120, 120, 0, -115)) + dot(120, 668)
G['k'] = line((0, A), (0, B)) + line((300, X), (0, 205)) + line((112, 292), (320, B))
G['l'] = line((0, A), (0, B))
G['m'] = line((0, X), (0, B)) + arch(0, 290) + arch(290, 290)
G['n'] = line((0, X), (0, B)) + arch(0, 330)
G['o'] = bowl()
G['p'] = line((0, X), (0, D)) + bowl()
G['q'] = bowl() + line((BW, X), (BW, D))
G['r'] = line((0, X), (0, B)) + path(('M', 0, X - 170), arc(165, X - 170, 165, 170, 180, 52))
G['s'] = path(arc(148, X - 95, 148, 95, 28, 270), arc(148, B + 95, 148, 95, 90, -152))
G['t'] = path(('M', 95, 650), ('L', 95, B + 118), arc(213, B + 118, 118, 118, 180, 292)) + line((0, X), (250, X))
G['u'] = path(('M', 0, X), ('L', 0, B + 170), arc(165, B + 170, 165, 170, 180, 360), ('L', 330, X)) + line((330, X), (330, B))
G['v'] = line((0, X), (170, B), (340, X))
G['w'] = line((0, X), (130, B), (260, 400), (390, B), (520, X))
G['x'] = line((0, X), (330, B)) + line((330, X), (0, B))
G['y'] = line((0, X), (172, B + 10)) + line((340, X), (105, D))
G['z'] = line((0, X), (320, X), (0, B), (320, B))

G['zero'] = ring(210, M, 210, T - M)
G['one'] = line((0, T - 130), (165, T), (165, B))
G['two'] = path(arc(200, T - 180, 180, 180, 160, -40), ('L', 0, B), ('L', 400, B))
G['three'] = path(arc(170, T - 140, 150, 140, 150, -90), arc(170, B + 140, 170, 140, 90, -150))
G['four'] = line((310, B), (310, T), (0, 235), (430, 235))
G['five'] = path(('M', 360, T), ('L', 62, T), ('L', 45, 375), arc(185, B + 172, 195, 172, 130, -150))
G['six'] = ring(200, B + 180, 200, 180) + path(('M', 4, B + 200), ('C', 4, 470, 120, T, 315, T))
G['seven'] = line((0, T), (400, T), (150, B))
G['eight'] = ring(190, T - 132, 150, 132) + ring(190, B + 148, 190, 148)
G['nine'] = ring(200, T - 180, 200, 180) + path(('M', 396, T - 200), ('C', 396, 230, 280, B, 85, B))

G['period'] = dot(0, B)
G['comma'] = dot(40, B) + line((40, B), (0, -70))
G['colon'] = dot(0, B) + dot(0, X - 20)
G['semicolon'] = dot(40, X - 20) + dot(40, B) + line((40, B), (0, -70))
G['exclam'] = line((0, T), (0, 285)) + dot(0, B)
G['question'] = path(arc(165, T - 160, 165, 160, 170, -55), ('L', 175, 275)) + dot(175, B)
G['hyphen'] = line((0, 300), (250, 300))
G['endash'] = line((0, 300), (420, 300))
G['emdash'] = line((0, 300), (720, 300))
G['underscore'] = line((0, -75), (460, -75))
G['quotesingle'] = line((0, T), (0, 520))
G['quotedbl'] = line((0, T), (0, 520)) + line((200, T), (200, 520))
G['quoteright'] = dot(40, T) + line((40, T), (0, 520))
G['quoteleft'] = dot(0, 540) + line((0, 540), (40, T))
G['quotedblright'] = dot(40, T) + line((40, T), (0, 520)) + dot(250, T) + line((250, T), (210, 520))
G['quotedblleft'] = dot(0, 540) + line((0, 540), (40, T)) + dot(210, 540) + line((210, 540), (250, T))
G['periodcentered'] = dot(0, 300)
G['ellipsis'] = dot(0, B) + dot(230, B) + dot(460, B)
G['parenleft'] = path(('M', 150, 730), ('C', -50, 500, -50, 110, 150, -120))
G['parenright'] = path(('M', 0, 730), ('C', 200, 500, 200, 110, 0, -120))
G['bracketleft'] = line((170, 730), (0, 730), (0, -120), (170, -120))
G['bracketright'] = line((0, 730), (170, 730), (170, -120), (0, -120))
G['braceleft'] = path(('M', 190, 730), ('C', 70, 730, 105, 600, 105, 460), ('C', 105, 360, 70, 315, 0, 305), ('C', 70, 295, 105, 250, 105, 150), ('C', 105, 10, 70, -120, 190, -120))
G['braceright'] = path(('M', 0, 730), ('C', 120, 730, 85, 600, 85, 460), ('C', 85, 360, 120, 315, 190, 305), ('C', 120, 295, 85, 250, 85, 150), ('C', 85, 10, 120, -120, 0, -120))
G['slash'] = line((0, -50), (290, 730))
G['backslash'] = line((0, 730), (290, -50))
G['bar'] = line((0, 730), (0, -120))
G['plus'] = line((0, 320), (370, 320)) + line((185, 135), (185, 505))
G['equal'] = line((0, 230), (370, 230)) + line((0, 420), (370, 420))
G['less'] = line((350, 540), (0, 320), (350, 100))
G['greater'] = line((0, 540), (350, 320), (0, 100))
G['asterisk'] = line((150, 380), (150, 640)) + line((38, 445), (262, 575)) + line((38, 575), (262, 445))
G['numbersign'] = line((110, B), (190, T)) + line((330, B), (410, T)) + line((0, 250), (500, 250)) + line((20, 450), (520, 450))
G['dollar'] = G['S'] + line((182, -50), (182, 750))
G['percent'] = ring(95, T - 95, 95, 95) + ring(505, B + 95, 95, 95) + line((120, B), (480, T))
G['ampersand'] = path(('M', 440, B), ('L', 120, 460), ('C', 70, 540, 110, T, 205, T), ('C', 295, T, 325, 540, 262, 480), ('L', 80, 335), ('C', -35, 240, 20, B, 195, B), ('C', 305, B, 385, 150, 430, 300))
G['at'] = path(arc(330, 290, 330, 330, -48, 310), ('C', 660, 150, 480, 110, 465, 240)) + ring(335, 290, 130, 140) + line((465, 430), (465, 240))
G['asciicircum'] = line((0, 430), (170, T), (340, 430))
G['asciitilde'] = path(('M', 0, 290), ('C', 80, 420, 160, 420, 220, 330), ('C', 280, 240, 360, 240, 440, 370))
G['grave'] = line((0, 700), (110, 580))
G['euro'] = path(arc(300, M, 255, T - M, 48, 312)) + line((0, M + 70), (330, M + 70)) + line((0, M - 70), (300, M - 70))
G['sterling'] = path(('M', 370, T - 60), arc(250, T - 130, 120, 130, 30, 180), ('L', 130, B + 40), ('C', 130, B, 80, B, 30, B), ('L', 400, B)) + line((30, M), (300, M))
G['space'] = []

CMAP = {c: c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'}
CMAP.update({'0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine',
             ' ': 'space', ' ': 'space', '.': 'period', ',': 'comma', ':': 'colon', ';': 'semicolon', '!': 'exclam', '?': 'question', '-': 'hyphen',
             '–': 'endash', '—': 'emdash', '_': 'underscore', "'": 'quotesingle', '"': 'quotedbl', '’': 'quoteright', '‘': 'quoteleft',
             '”': 'quotedblright', '“': 'quotedblleft', '·': 'periodcentered', '…': 'ellipsis', '(': 'parenleft', ')': 'parenright',
             '[': 'bracketleft', ']': 'bracketright', '{': 'braceleft', '}': 'braceright', '/': 'slash', '\\': 'backslash', '|': 'bar', '+': 'plus',
             '=': 'equal', '<': 'less', '>': 'greater', '*': 'asterisk', '#': 'numbersign', '$': 'dollar', '%': 'percent', '&': 'ampersand', '@': 'at',
             '^': 'asciicircum', '~': 'asciitilde', '`': 'grave', '€': 'euro', '£': 'sterling'})

# Accented letters: the base letter plus a mark drawn above (or below) its middle.
MARKS = {
    'acute': lambda x, y: line((x - 35, y), (x + 55, y + 95)), 'grave': lambda x, y: line((x + 35, y), (x - 55, y + 95)),
    'circumflex': lambda x, y: line((x - 85, y), (x, y + 85), (x + 85, y)), 'dieresis': lambda x, y: dot(x - 80, y + 40, 56) + dot(x + 80, y + 40, 56),
    'tilde': lambda x, y: path(('M', x - 100, y + 15), ('C', x - 60, y + 95, x - 10, y + 80, x, y + 45), ('C', x + 10, y + 10, x + 60, y - 5, x + 100, y + 75)),
    'ring': lambda x, y: ring(x, y + 55, 52, 52), 'cedilla': lambda x, y: path(('M', x, -30), arc(x - 10, -110, 60, 55, 60, -150)),
}
ACC = {'acute': ('AEIOUYaeiouy', 'ÁÉÍÓÚÝáéíóúý'), 'grave': ('AEIOUaeiou', 'ÀÈÌÒÙàèìòù'),
       'circumflex': ('AEIOUaeiou', 'ÂÊÎÔÛâêîôû'), 'dieresis': ('AEIOUaeiouy', 'ÄËÏÖÜäëïöüÿ'),
       'tilde': ('ANOano', 'ÃÑÕãñõ'), 'ring': ('Aa', 'Åå'), 'cedilla': ('Cc', 'Çç')}
G['dotlessi'] = line((0, X), (0, B)); THIN = set()


def extent(strokes):
    xs = [v for s in strokes for c in s for v in (c[1:][0::2] if c[0] != 'DOT' else (c[1] - c[3] + H, c[1] + c[3] - H))]
    return min(xs), max(xs)


for mark, (bases, chars) in ACC.items():
    for base, ch in zip(bases, chars):
        b = 'dotlessi' if base == 'i' else base; lo, hi = extent(G[b]); name = base + mark
        top = (T if base.isupper() else X) + H + 62
        G[name] = G[b] + [list(s) + [('THIN',)] for s in MARKS[mark]((lo + hi) / 2, top)]; CMAP[ch] = name


SHIFT = {}


def skeleton(strokes, dx):
    """The centre lines as SVG path data (font units, y up), for drawing the letter stroke by stroke."""
    out = []
    for s in strokes:
        thin = ('THIN',) in s; s = [c for c in s if c != ('THIN',)]; d = []; open_ = False; f = lambda *v: ' '.join(str(round(n + (dx if i % 2 == 0 else 0))) for i, n in enumerate(v))
        if s[0][0] == 'DOT':
            _, x, y, r = s[0]; out.append({'d': f'M{f(x, y)}l0 .01', 'w': round(2 * r * (.9 if thin else 1))}); continue
        for c in s:
            if c[0] == 'M' or (c[0] == 'S' and not open_): d.append('M' + f(*c[1:])); open_ = True
            elif c[0] in 'LS': d.append('L' + f(*c[1:]))
            elif c[0] == 'C': d.append('C' + f(*c[1:]))
            elif c[0] == 'Z': d.append('Z')
        out.append({'d': ''.join(d), 'w': MARK_W if thin else W})
    return out


def outline(strokes):
    """Roll the rope along every centre line and merge it into one outline, with the left edge at SB."""
    whole = pathops.Path()
    for s in strokes:
        thin = ('THIN',) in s; s = [c for c in s if c != ('THIN',)]; w = MARK_W if thin else W
        p = pathops.Path(); pen = p.getPen(); open_ = False
        if s[0][0] == 'DOT':
            _, x, y, r = s[0]; r = r * (.9 if thin else 1)
            for c in arc(x, y, r, r, 0, 360): (pen.moveTo((c[1], c[2])) if c[0] == 'S' else pen.curveTo((c[1], c[2]), (c[3], c[4]), (c[5], c[6])))
            pen.closePath(); whole = pathops.op(whole, p, pathops.PathOp.UNION, fix_winding=True); continue
        closed = False
        for c in s:
            if c[0] == 'M' or (c[0] == 'S' and not open_): pen.moveTo((c[1], c[2])); open_ = True
            elif c[0] in 'LS': pen.lineTo((c[1], c[2]))
            elif c[0] == 'C': pen.curveTo((c[1], c[2]), (c[3], c[4]), (c[5], c[6]))
            elif c[0] == 'Z': pen.closePath(); closed = True
        if not closed: pen.endPath()
        p.stroke(w, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4); p.convertConicsToQuads(0.25)
        whole = pathops.op(whole, p, pathops.PathOp.UNION, fix_winding=True)
    whole.simplify(fix_winding=True)
    if not list(whole.segments): return whole, 250
    x0, _, x1, _ = whole.bounds
    moved = pathops.Path(); whole.draw(TransformPen(moved.getPen(), (1, 0, 0, 1, SB - x0, 0))); SHIFT[id(strokes)] = SB - x0
    return moved, round(x1 - x0 + 2 * SB)


def to_glyph(p, dx=0, dy=0):
    pen = TTGlyphPen(None)
    p.draw(TransformPen(Cu2QuPen(pen, 1.0, reverse_direction=True), (1, 0, 0, 1, dx, dy)))
    return pen.glyph()


def base(family, glyphs, metrics, extra_order=()):
    order = ['.notdef'] + sorted(g for g in glyphs if g != '.notdef') + list(extra_order)
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order)
    fb.setupCharacterMap({ord(c): n for c, n in CMAP.items()})
    fb.setupGlyf(glyphs); fb.setupHorizontalMetrics(metrics); fb.setupHorizontalHeader(ascent=900, descent=-260)
    ps = family.replace(' ', '') + '-Regular'
    fb.setupNameTable({'copyright': COPYRIGHT, 'familyName': family, 'styleName': 'Regular', 'uniqueFontIdentifier': f'{VERSION};GNMS;{ps}',
                       'fullName': family, 'version': f'Version {VERSION}', 'psName': ps,
                       'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
                       'licenseInfoURL': 'https://openfontlicense.org'})
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=940, usWinDescent=300, usWeightClass=800, sxHeight=520, sCapHeight=700, achVendID='GNMS')
    fb.setupPost(); fb.setupDummyDSIG() if False else None
    fb.font['head'].created = fb.font['head'].modified = 0     # no build time in the file
    return fb.font


def save(f, stem):
    f.flavor = None; f.save(HERE / f'{stem}.ttf')
    f.flavor = 'woff2'; f.save(HERE / f'{stem}.woff2'); f.flavor = None
    print(stem, (HERE / f'{stem}.ttf').stat().st_size, (HERE / f'{stem}.woff2').stat().st_size)


def main():
    paths, adv = {}, {}
    for name, strokes in G.items():
        paths[name], adv[name] = outline(strokes)
    adv['space'] = 250
    import json
    skel = {c: {'a': adv[n], 's': skeleton(G[n], SHIFT.get(id(G[n]), 0))} for c, n in sorted(CMAP.items()) if c != '\u00a0'}
    (HERE / 'skeletons.json').write_text(json.dumps(skel, separators=(',', ':'), ensure_ascii=True) + '\n', encoding='utf-8', newline='\n')
    box = pathops.Path(); pen = box.getPen(); pen.moveTo((60, 0)); pen.lineTo((60, 700)); pen.lineTo((440, 700)); pen.lineTo((440, 0)); pen.closePath()
    paths['.notdef'], adv['.notdef'] = box, 500
    glyphs = {n: to_glyph(p) for n, p in paths.items()}
    save(base('Gnomus Clay', glyphs, {n: (adv[n], 0) for n in glyphs}), 'GnomusClay-Regular')

    lay, layers = dict(glyphs), {}
    for n, p in paths.items():
        if n in ('.notdef', 'space'): continue
        lay[n + '.sh'] = to_glyph(p, *SHADOW); lay[n + '.hi'] = to_glyph(p, *LIGHT); lay[n + '.face'] = to_glyph(p)
        layers[n] = [(n + '.sh', 2), (n + '.hi', 1), (n + '.face', 0)]
    extra = [n + s for n in sorted(layers) for s in ('.sh', '.hi', '.face')]
    r = base('Gnomus Clay Relief', lay, {n: (adv[n.split('.')[0] if n != '.notdef' else n], 0) for n in lay}, ())
    rgba = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1.0,)
    r['COLR'] = buildCOLR(layers); r['CPAL'] = buildCPAL([[rgba(CLAY), rgba(CLAY_HI), rgba(CLAY_LO)]])
    save(r, 'GnomusClayRelief-Regular')
    print(len(glyphs), 'glyphs,', len(CMAP), 'characters')


if __name__ == '__main__':
    main()
