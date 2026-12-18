"""Episode 6: Gus the Grey Crayon. Lesson: everyone belongs; every colour makes the picture better."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
import cairocffi as cairo
from park import W, H, FPS, ease, rgb, fade, heart, bubble, caption, blink_at
from story import Story, title_card, lesson_card, outlined

DESK = 1560
PX0, PY0, PX1, PY1 = 110, 610, 970, 1130   # the paper

def desk_background():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, DESK)
    g.add_color_stop_rgb(0, *rgb('#ffe9d6')); g.add_color_stop_rgb(1, *rgb('#fbd9c0'))
    c.set_source(g); c.paint()
    # wallpaper dots
    for y in range(80, DESK - 60, 90):
        for x in range(40 + (y // 90 % 2) * 45, W, 90):
            c.set_source_rgba(1, 1, 1, 0.55); c.arc(x, y, 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#d79a62')); c.rectangle(0, DESK, W, H - DESK); c.fill()
    c.set_source_rgb(*rgb('#c58650'))
    for y in range(DESK + 50, H, 70):
        c.rectangle(0, y, W, 5); c.fill()
    c.set_source_rgb(*rgb('#b97a44')); c.rectangle(0, DESK, W, 14); c.fill()
    return s

S = Story(desk_background)
SCENES, starts, render_frame = S.SCENES, S.starts, S.render_frame

COLORS = {'yellow': '#ffd23f', 'green': '#5fc35a', 'blue': '#4aa8ff', 'pink': '#ff7fb6', 'grey': '#9aa0a8', 'orange': '#ff9a3c'}

def crayon(c, x, y, name, s=1.0, mood='happy', blink=False, rot=0.0, hop=0.0):
    """A crayon standing with its base at (x, y), tip up."""
    col = rgb(COLORS[name]); dark = tuple(v * 0.78 for v in col)
    c.save(); c.translate(x, y - hop); c.rotate(rot); c.scale(s, s)
    w, h = 70, 300
    c.set_source_rgb(*col); c.rectangle(-w / 2, -h, w, h); c.fill()
    c.move_to(-w / 2, -h); c.line_to(0, -h - 80); c.line_to(w / 2, -h); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#f4ead8')); c.move_to(-w / 2 + 12, -h); c.line_to(0, -h - 52); c.line_to(w / 2 - 12, -h); c.close_path(); c.fill()
    c.set_source_rgb(*col); c.move_to(-12, -h - 52); c.line_to(0, -h - 80); c.line_to(12, -h - 52); c.close_path(); c.fill()
    c.set_source_rgb(*dark)
    for yy in (-h + 18, -32):
        c.rectangle(-w / 2, yy, w, 12); c.fill()
    c.set_source_rgba(1, 1, 1, 0.25); c.rectangle(-w / 2 + 8, -h + 40, 10, h - 90); c.fill()
    # face
    fy = -h + 110
    c.set_source_rgb(*rgb('#2b1a10'))
    for ex in (-14, 14):
        if blink:
            c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(ex, fy, 8, 0.3, math.pi - 0.3); c.stroke()
        else:
            c.save(); c.translate(ex, fy); c.scale(0.85, 1); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(ex + 3, fy - 4, 3, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*rgb('#2b1a10'))
    c.set_source_rgba(*rgb('#ff8fa3'), 0.6)
    for ex in (-24, 24):
        c.arc(ex, fy + 20, 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2b1a10')); c.set_line_width(4.5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == 'happy':
        c.arc(0, fy + 16, 11, 0.35, math.pi - 0.35); c.stroke()
    elif mood == 'sad':
        c.arc(0, fy + 34, 10, math.pi + 0.5, 2 * math.pi - 0.5); c.stroke()
    elif mood == 'open':
        c.save(); c.translate(0, fy + 24); c.scale(1, 1.2); c.arc(0, 0, 8, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()

def paper(c, a=1.0):
    c.save(); c.set_source_rgba(0, 0, 0, 0.08 * a); c.rectangle(PX0 + 10, PY0 + 12, PX1 - PX0, PY1 - PY0); c.fill()
    c.set_source_rgba(1, 1, 1, a); c.rectangle(PX0, PY0, PX1 - PX0, PY1 - PY0); c.fill(); c.restore()

def stroke_style(c, col, wdt=16):
    c.set_source_rgb(*rgb(col)); c.set_line_width(wdt); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)

def draw_sky(c, p):
    if p <= 0: return
    stroke_style(c, COLORS['blue'], 14)
    rows = 6
    for r in range(rows):
        k = max(0, min(1, p * rows - r))
        if k <= 0: break
        y = PY0 + 40 + r * 28
        c.move_to(PX0 + 30, y)
        x = PX0 + 30
        while x < PX0 + 30 + (PX1 - PX0 - 60) * k:
            x += 40; c.line_to(x, y + (10 if (x // 40) % 2 else -10))
        c.stroke()
    return

def draw_sun(c, p, tip=None):
    if p <= 0: return None
    stroke_style(c, COLORS['yellow'], 18)
    cx, cy, r = PX1 - 150, PY0 + 150, 70
    a1 = -math.pi / 2 + 2 * math.pi * min(1, p * 1.4)
    c.arc(cx, cy, r, -math.pi / 2, a1); c.stroke()
    rays = max(0, (p - 0.7) / 0.3)
    for k in range(int(8 * rays)):
        a = k * math.pi / 4
        c.move_to(cx + (r + 18) * math.cos(a), cy + (r + 18) * math.sin(a))
        c.line_to(cx + (r + 50) * math.cos(a), cy + (r + 50) * math.sin(a)); c.stroke()
    return cx + r * math.cos(a1), cy + r * math.sin(a1)

def draw_grass(c, p):
    if p <= 0: return None
    stroke_style(c, COLORS['green'], 14)
    y0 = PY1 - 70
    end = PX0 + 30 + (PX1 - PX0 - 60) * p
    c.move_to(PX0 + 30, y0)
    x = PX0 + 30
    while x < end:
        c.line_to(x + 12, y0 - 40); c.line_to(x + 24, y0); x += 24
    c.stroke()
    return x, y0 - 20

def draw_kitten(c, p):
    if p <= 0: return None
    stroke_style(c, '#7b818a', 12)
    cx, cy = 560, PY1 - 150
    segs = []
    def ellipse(x, y, rx, ry, a0, a1):
        return [(x + rx * math.cos(a0 + (a1 - a0) * i / 24), y + ry * math.sin(a0 + (a1 - a0) * i / 24)) for i in range(25)]
    segs.append(ellipse(cx, cy, 110, 70, math.pi, 3 * math.pi))                   # body
    segs.append(ellipse(cx - 120, cy - 80, 60, 55, 0, 2 * math.pi))                # head
    segs.append([(cx - 165, cy - 120), (cx - 155, cy - 175), (cx - 125, cy - 132)])   # ear
    segs.append([(cx - 112, cy - 134), (cx - 85, cy - 175), (cx - 75, cy - 120)])     # ear
    segs.append([(cx + 105, cy - 10), (cx + 160, cy - 60), (cx + 150, cy - 120), (cx + 120, cy - 130)])  # tail
    total = len(segs); last = None
    for i, pts in enumerate(segs):
        k = max(0, min(1, p * total - i))
        if k <= 0: break
        n = max(2, int(len(pts) * k))
        c.move_to(*pts[0])
        for q in pts[1:n]: c.line_to(*q)
        c.stroke(); last = pts[n - 1]
    if p > 0.95:
        c.set_source_rgb(*rgb('#2b1a10'))
        for ex in (-140, -102):
            c.arc(cx + ex, cy - 88, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#ff8fa3')); c.arc(cx - 121, cy - 70, 7, 0, 2 * math.pi); c.fill()
    return last

def picture(c, sky=1, sun=1, grass=1, kitten=0):
    draw_sky(c, sky); draw_sun(c, sun); draw_grass(c, grass); return draw_kitten(c, kitten)

def drawing_crayon(c, name, pos, t):
    if pos is None: return
    x, y = pos
    crayon(c, x + 60, y + 45, name, 0.75, 'happy', blink_at(t), rot=0.6)

ROW = [('yellow', 340), ('green', 470), ('blue', 600), ('pink', 730), ('orange', 860)]
GUS_X = 150
BASE = DESK + 50

def row(c, t, skip=(), mood=None, hop=False):
    for k, (n, x) in enumerate(ROW):
        if n in skip: continue
        crayon(c, x, BASE, n, 0.9, (mood or {}).get(n, 'happy'), blink_at(t, k * 0.7),
               hop=abs(math.sin(t * 6 + k)) * 40 if hop else 0)

def gus(c, t, mood='happy', x=GUS_X, hop=0.0, rot=0.0):
    crayon(c, x, BASE, 'grey', 0.82, mood, blink_at(t, 2.1), hop=hop, rot=rot)

@S.scene(4.5)
def s_title(c, t, d, T):
    crayon(c, 540, BASE, 'grey', 1.3, 'happy', blink_at(t), hop=abs(math.sin(t * 3)) * 25)
    title_card(c, t, d, ['Gus the', 'Grey Crayon'])

@S.scene(6.0)
def s_box(c, t, d, T):
    for k, (n, x) in enumerate(ROW + [('grey', GUS_X)]):
        up = ease((t - 0.4 - k * 0.3) / 0.4)
        crayon(c, x, BASE - 60 + (1 - up) * 380, n, 0.9 if n != 'grey' else 0.82, 'happy', blink_at(t, k))
    c.set_source_rgb(*rgb('#e85d5d')); c.rectangle(50, 1400, W - 100, 360); c.fill()
    c.set_source_rgb(*rgb('#ffd23f')); c.rectangle(50, 1400, W - 100, 26); c.fill()
    outlined(c, 'CRAYONS', 540, 1620, 110, fill='#ffd23f')
    caption(c, ['In a big box', 'lived lots of crayons.'], fade(t, d))

@S.scene(5.5)
def s_paper(c, t, d, T):
    paper(c, ease((t - 0.5) / 0.6))
    row(c, t, hop=t > 1.2)
    gus(c, t)
    caption(c, ['Today, they were drawing', 'a picture together!'], fade(t, d))

@S.scene(8.0)
def s_draw(c, t, d, T):
    paper(c)
    sun = ease(t / 2.4); grass = ease((t - 2.6) / 2.4); sky = ease((t - 5.2) / 2.4)
    draw_sky(c, sky); tip_sun = draw_sun(c, sun); tip_grass = draw_grass(c, grass)
    active = 'yellow' if t < 2.6 else 'green' if t < 5.2 else 'blue'
    if active == 'yellow': drawing_crayon(c, 'yellow', tip_sun, t)
    elif active == 'green': drawing_crayon(c, 'green', tip_grass, t)
    else: drawing_crayon(c, 'blue', (PX0 + 30 + (PX1 - PX0 - 60) * min(1, (sky * 6) % 1 + 0.001), PY0 + 40 + min(5, int(sky * 6)) * 28), t)
    row(c, t, skip=(active,))
    gus(c, t)
    caption(c, ['Yellow drew the sun.', 'Green drew the grass.', 'Blue drew the sky.'], fade(t, d))

@S.scene(5.5)
def s_watch(c, t, d, T):
    paper(c); picture(c)
    row(c, t)
    gus(c, t, 'sad' if t > 1.5 else 'happy')
    caption(c, ['But Gus, the grey crayon,', 'just watched.'], fade(t, d))

@S.scene(6.0)
def s_nobody(c, t, d, T):
    paper(c); picture(c)
    row(c, t)
    gus(c, t, 'sad', x=GUS_X + 10 * ease(t / 2))
    ba = ease((t - 0.6) / 0.3)
    if ba > 0: bubble(c, 40, 1150, 520, 110, 150, 1, 'Nobody needs grey...', 46, ba)
    caption(c, ['"Nobody needs grey,"', 'he whispered.'], fade(t, d))

@S.scene(7.0)
def s_pink(c, t, d, T):
    paper(c); picture(c)
    row(c, t, mood={'pink': 'open' if 0.5 < t < 3.0 else 'happy'})
    gus(c, t, 'sad' if t < 3.2 else 'open', hop=abs(math.sin(t * 6)) * 20 if t > 3.4 else 0)
    ba = ease((t - 0.5) / 0.3)
    if ba > 0: bubble(c, 330, 1150, 620, 110, 730, -1, 'We need a kitten! Gus?', 48, ba)
    caption(c, ['Then Pink said, "Our picture', 'needs a kitten! Gus,', 'can you help?"'], fade(t, d))

@S.scene(6.5)
def s_kitten(c, t, d, T):
    paper(c); p = ease((t - 0.3) / 5.0)
    tip = picture(c, kitten=p)
    row(c, t)
    if p < 1 and tip:
        crayon(c, tip[0] + 60, tip[1] + 45, 'grey', 0.75, 'happy', blink_at(t), rot=0.6)
    else:
        gus(c, t, 'happy')
    caption(c, ['Gus drew a soft,', 'fluffy kitty.'], fade(t, d))

@S.scene(6.0)
def s_cheer(c, t, d, T):
    paper(c); picture(c, kitten=1)
    row(c, t, mood={n: 'open' for n, _ in ROW}, hop=True)
    gus(c, t, 'happy', hop=abs(math.sin(t * 6)) * 40)
    for i in range(4):
        ht = t - 0.6 - i * 0.5
        if ht > 0: heart(c, 300 + i * 160 + math.sin(ht * 3) * 20, 1200 - ht * 120, 0.9, max(0, 1 - ht / 3))
    caption(c, ['Everyone cheered.', 'The picture was perfect!'], fade(t, d))

@S.scene(7.0)
def s_lesson(c, t, d, T):
    paper(c); picture(c, kitten=1)
    row(c, t)
    gus(c, t, 'happy')
    lesson_card(c, t, d, ['Everyone belongs.', 'Every color makes', 'the picture better.'])
