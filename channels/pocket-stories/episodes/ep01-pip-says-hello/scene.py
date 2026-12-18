import math, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
GROUND = 1420

def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

# ---------- static background ----------
def make_background():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, GROUND)
    g.add_color_stop_rgb(0, *rgb('#9fd8f5'))
    g.add_color_stop_rgb(1, *rgb('#fdf3dc'))
    c.set_source(g); c.paint()
    # sun
    rg = cairo.RadialGradient(860, 330, 40, 860, 330, 230)
    rg.add_color_stop_rgba(0, 1, 0.93, 0.6, 1)
    rg.add_color_stop_rgba(0.45, 1, 0.9, 0.55, 0.9)
    rg.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    c.set_source(rg); c.arc(860, 330, 230, 0, 2 * math.pi); c.fill()
    # far hill
    c.set_source_rgb(*rgb('#a8d98a'))
    c.move_to(0, 1180); c.curve_to(300, 1020, 600, 1120, 1080, 1060)
    c.line_to(1080, H); c.line_to(0, H); c.close_path(); c.fill()
    # trees on far hill
    for tx, ty, r in [(150, 1090, 70), (240, 1070, 55), (930, 1060, 80)]:
        c.set_source_rgb(*rgb('#8a6a4a')); c.rectangle(tx - 10, ty, 20, 70); c.fill()
        c.set_source_rgb(*rgb('#6fb85c'))
        for dx, dy, rr in [(0, -20, r), (-r * .6, 10, r * .7), (r * .6, 10, r * .7)]:
            c.arc(tx + dx, ty + dy, rr, 0, 2 * math.pi); c.fill()
    # near ground
    c.set_source_rgb(*rgb('#7cc46a'))
    c.move_to(0, 1300); c.curve_to(350, 1250, 700, 1330, 1080, 1270)
    c.line_to(1080, H); c.line_to(0, H); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#6db55c'))
    c.rectangle(0, 1600, W, H - 1600); c.fill()
    # flowers
    import random
    random.seed(3)
    for _ in range(28):
        fx = random.uniform(30, 1050); fy = random.uniform(1330, 1880)
        col = random.choice(['#ffffff', '#ffd1e3', '#ffe27a', '#d9c8ff'])
        c.set_source_rgb(*rgb(col))
        for k in range(5):
            a = k * 2 * math.pi / 5
            c.arc(fx + 11 * math.cos(a), fy + 11 * math.sin(a), 9, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#f4b63f')); c.arc(fx, fy, 7, 0, 2 * math.pi); c.fill()
    return s

def cloud(c, x, y, s):
    c.set_source_rgba(1, 1, 1, 0.92)
    for dx, dy, r in [(0, 0, 60), (60, -25, 70), (125, 0, 58), (60, 20, 55)]:
        c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); c.fill()

# ---------- characters ----------
def pip(c, x, y, s=1.0, blink=False, look=0.0, blush=0.0, curl=0.0, mouth='smile', wave=0.0, breathe=1.0):
    """Pip the hedgehog, standing at foot position (x, y), facing right."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if curl > 0.01:
        # roll into a spiky ball
        r = 130
        c.save(); c.translate(0, -r)
        c.rotate(math.sin(curl * 9) * 0.08 * curl)
        n = 22
        c.set_source_rgb(*rgb('#6b4027'))
        for k in range(n):
            a = k * 2 * math.pi / n
            c.move_to((r - 10) * math.cos(a - 0.14), (r - 10) * math.sin(a - 0.14))
            c.line_to((r + 45) * math.cos(a), (r + 45) * math.sin(a))
            c.line_to((r - 10) * math.cos(a + 0.14), (r - 10) * math.sin(a + 0.14))
            c.close_path(); c.fill()
        c.set_source_rgb(*rgb('#8b5a3c')); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
        # tiny closed eye peeking
        c.set_source_rgb(*rgb('#3a2418')); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(55, -15, 16, 0.2, math.pi - 0.2); c.stroke()
        c.set_source_rgba(*rgb('#ff8fa3'), 0.6); c.arc(70, 20, 18, 0, 2 * math.pi); c.fill()
        c.restore(); c.restore(); return
    c.scale(1.0, breathe)
    # feet
    c.set_source_rgb(*rgb('#5a3522'))
    for fx in (-45, 45):
        c.save(); c.translate(fx, -14); c.scale(1.4, 0.75); c.arc(0, 0, 24, 0, 2 * math.pi); c.restore(); c.fill()
    # back spikes
    c.set_source_rgb(*rgb('#6b4027'))
    for k in range(13):
        a = math.pi * 0.55 + k * (math.pi * 1.25) / 12
        bx, by = 125 * math.cos(a), -150 + 140 * math.sin(a)
        tx, ty = 190 * math.cos(a), -150 + 200 * math.sin(a)
        nx, ny = -math.sin(a) * 26, math.cos(a) * 26
        c.move_to(bx + nx, by + ny); c.line_to(tx, ty); c.line_to(bx - nx, by - ny); c.close_path(); c.fill()
    # body
    c.set_source_rgb(*rgb('#8b5a3c'))
    c.save(); c.translate(0, -150); c.scale(1.0, 1.08); c.arc(0, 0, 135, 0, 2 * math.pi); c.restore(); c.fill()
    # face / belly
    c.set_source_rgb(*rgb('#f6dcb7'))
    c.save(); c.translate(55, -130); c.scale(0.85, 1.0); c.arc(0, 0, 105, 0, 2 * math.pi); c.restore(); c.fill()
    # snout
    c.save(); c.translate(130 + look * 6, -165); c.scale(1.2, 0.85); c.arc(0, 0, 40, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*rgb('#f6dcb7')); c.fill()
    c.set_source_rgb(*rgb('#3a2418')); c.arc(170 + look * 6, -170, 14, 0, 2 * math.pi); c.fill()
    # ear
    c.set_source_rgb(*rgb('#8b5a3c')); c.arc(10, -270, 26, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#e8a98f')); c.arc(10, -270, 13, 0, 2 * math.pi); c.fill()
    # eye
    ex, ey = 85 + look * 8, -200 + abs(look) * 10
    c.set_source_rgb(*rgb('#2b1a10'))
    if blink:
        c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(ex, ey, 15, 0.3, math.pi - 0.3); c.stroke()
    else:
        c.save(); c.translate(ex, ey); c.scale(0.85, 1.0); c.arc(0, 0, 20, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(ex + 6, ey - 7, 6.5, 0, 2 * math.pi); c.fill()
    # cheek
    c.set_source_rgba(*rgb('#ff8fa3'), 0.35 + 0.5 * blush)
    c.save(); c.translate(100, -135); c.scale(1.3, 0.8); c.arc(0, 0, 22 + 6 * blush, 0, 2 * math.pi); c.restore(); c.fill()
    # mouth
    c.set_source_rgb(*rgb('#3a2418')); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mouth == 'smile':
        c.arc(140, -140, 18, 0.35, math.pi - 0.6); c.stroke()
    elif mouth == 'small':
        c.move_to(132, -128); c.line_to(150, -128); c.stroke()
    elif mouth == 'open':
        c.save(); c.translate(142, -128); c.scale(1.0, 1.3); c.arc(0, 0, 10, 0, 2 * math.pi); c.restore(); c.fill()
    # arm (waves)
    c.save(); c.translate(70, -95); c.rotate(-0.4 - wave * 1.6)
    c.set_source_rgb(*rgb('#5a3522'))
    c.save(); c.translate(0, 34); c.scale(0.7, 1.3); c.arc(0, 0, 24, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()
    c.restore()

def bun(c, x, y, s=1.0, blink=False, hop=0.0, mouth='smile', ear=0.0):
    """Bun the bunny at foot position (x, y), facing left."""
    c.save(); c.translate(x, y - hop); c.scale(s, s)
    c.set_source_rgb(*rgb('#e6e1ea'))
    for fx in (-50, 40):
        c.save(); c.translate(fx, -14); c.scale(1.5, 0.7); c.arc(0, 0, 26, 0, 2 * math.pi); c.restore(); c.fill()
    # tail
    c.set_source_rgb(1, 1, 1); c.arc(115, -100, 32, 0, 2 * math.pi); c.fill()
    # body
    c.set_source_rgb(*rgb('#f7f4fa'))
    c.save(); c.translate(15, -120); c.scale(1.05, 1.0); c.arc(0, 0, 110, 0, 2 * math.pi); c.restore(); c.fill()
    # ears
    for ex, rot in ((-60, -0.18 - ear), (5, 0.12 + ear * 0.5)):
        c.save(); c.translate(ex, -310); c.rotate(rot)
        c.set_source_rgb(*rgb('#f7f4fa'))
        c.save(); c.translate(0, -110); c.scale(0.38, 1.0); c.arc(0, 0, 115, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(*rgb('#ffc4d4'))
        c.save(); c.translate(0, -105); c.scale(0.2, 0.82); c.arc(0, 0, 105, 0, 2 * math.pi); c.restore(); c.fill()
        c.restore()
    # head
    c.set_source_rgb(*rgb('#f7f4fa')); c.arc(-40, -275, 95, 0, 2 * math.pi); c.fill()
    # eye
    ex, ey = -80, -295
    c.set_source_rgb(*rgb('#2b1a10'))
    if blink:
        c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(ex, ey, 14, 0.3, math.pi - 0.3); c.stroke()
    else:
        c.save(); c.translate(ex, ey); c.scale(0.85, 1.0); c.arc(0, 0, 19, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(ex - 5, ey - 7, 6, 0, 2 * math.pi); c.fill()
    # nose, cheek, mouth
    c.set_source_rgb(*rgb('#ff8fa3')); c.arc(-128, -262, 11, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*rgb('#ff8fa3'), 0.45)
    c.save(); c.translate(-85, -240); c.scale(1.3, 0.8); c.arc(0, 0, 20, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#3a2418')); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mouth == 'open':
        c.save(); c.translate(-118, -232); c.scale(1.0, 1.3); c.arc(0, 0, 11, 0, 2 * math.pi); c.restore(); c.fill()
    else:
        c.arc(-118, -245, 15, 0.6, math.pi - 0.35); c.stroke()
    c.restore()

def heart(c, x, y, s, a):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*rgb('#ff6f91'), a)
    c.move_to(0, 30); c.curve_to(-60, -10, -30, -55, 0, -25); c.curve_to(30, -55, 60, -10, 0, 30)
    c.fill(); c.restore()

def bubble(c, x, y, w, h, tail_x, tail_dir, text, size, a=1.0):
    c.save()
    c.set_source_rgba(1, 1, 1, a)
    r = 40
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path(); c.fill()
    c.move_to(tail_x - 25, y + h - 2); c.line_to(tail_x + tail_dir * 40, y + h + 70); c.line_to(tail_x + 25, y + h - 2)
    c.close_path(); c.fill()
    c.set_source_rgba(*rgb('#4a2f6b'), a)
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    e = c.text_extents(text)
    c.move_to(x + (w - e[2]) / 2 - e[0], y + (h - e[3]) / 2 - e[1])
    c.show_text(text)
    c.restore()

def caption(c, lines, a=1.0, y0=260, size=78):
    c.save()
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    lh = size * 1.3
    total = lh * len(lines)
    # soft panel
    pad = 40
    c.set_source_rgba(*rgb('#4a2f6b'), 0.55 * a)
    r = 50; x, y, w, h = 60, y0 - pad, W - 120, total + pad * 2 - size * 0.25
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path(); c.fill()
    for i, ln in enumerate(lines):
        e = c.text_extents(ln)
        c.move_to((W - e[2]) / 2 - e[0], y0 + i * lh + size * 0.95)
        c.set_source_rgba(1, 1, 1, a)
        c.show_text(ln)
    c.restore()

def fade(t, d, fi=0.5, fo=0.5):
    return min(ease(t / fi), ease((d - t) / fo))

# ---------- scenes ----------
def blink_at(t, offs=0.0):
    return ((t + offs) % 3.1) < 0.13

SCENES = []
def scene(d):
    def deco(f):
        SCENES.append((f, d)); return f
    return deco

def clouds(c, T):
    cloud(c, -200 + (T * 12) % 1500, 560, 1.0)
    cloud(c, 300 + (T * 8) % 1500 - 400, 780, 0.7)

@scene(4.5)
def s_title(c, t, d, T):
    clouds(c, T)
    pip(c, 540, GROUND + 80, 1.15, blink=blink_at(t), wave=0.5 + 0.5 * math.sin(t * 6), mouth='smile')
    a = fade(t, d, 0.6, 0.5)
    c.save()
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for txt, sz, yy, col in [('Pip Learns', 120, 380, '#ffffff'), ('to Say Hello', 120, 520, '#ffffff')]:
        c.set_font_size(sz); e = c.text_extents(txt)
        x = (W - e[2]) / 2 - e[0]
        c.move_to(x, yy); c.text_path(txt)
        c.set_source_rgba(*rgb('#4a2f6b'), a); c.set_line_width(22); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
        c.set_source_rgba(*rgb(col), a); c.fill()
    c.set_font_size(52); txt = 'Pocket Stories'; e = c.text_extents(txt)
    c.move_to((W - e[2]) / 2 - e[0], 640); c.set_source_rgba(*rgb('#4a2f6b'), a); c.show_text(txt)
    c.restore()

@scene(5.5)
def s_intro(c, t, d, T):
    clouds(c, T)
    bob = math.sin(t * 3) * 6
    pip(c, 470, GROUND + 80 + bob, 1.2, blink=blink_at(t, 1), mouth='smile')
    caption(c, ['This is Pip.', 'Pip is a little hedgehog.'], fade(t, d))

@scene(5.5)
def s_shy(c, t, d, T):
    clouds(c, T)
    pip(c, 470, GROUND + 80, 1.2, blink=blink_at(t, 2), look=-0.6, blush=ease(t / 1.5), mouth='small')
    caption(c, ['And Pip was very,', 'very shy.'], fade(t, d))

@scene(6.0)
def s_meet(c, t, d, T):
    clouds(c, T)
    k = ease(t / 2.5)
    hop = abs(math.sin(t * 5)) * 60 * (1 - k)
    pip(c, 280, GROUND + 80, 0.95, blink=blink_at(t), look=0.2, blush=0.4, mouth='small')
    bun(c, 1350 - 520 * k, GROUND + 80, 0.95, blink=blink_at(t, 1.5), hop=hop)
    caption(c, ['One day at the park,', 'Pip saw a bunny', 'named Bun.'], fade(t, d))

@scene(6.5)
def s_curl(c, t, d, T):
    clouds(c, T)
    curl = ease((t - 2.2) / 0.5)
    shake = math.sin(t * 40) * 6 * curl * (1 if t < 3.5 else 0.3)
    if curl < 0.5:
        pip(c, 280, GROUND + 80, 0.95, blink=blink_at(t), blush=0.8, mouth='open' if t > 1.6 else 'small', look=0.3)
    else:
        pip(c, 280 + shake, GROUND + 80, 0.95, curl=curl)
    bun(c, 830, GROUND + 80, 0.95, blink=blink_at(t, 1.5), ear=0.15 * ease((t - 2.4) / 0.4))
    if t < 2.6:
        caption(c, ['Pip wanted to say hello...'], fade(t, 2.6, 0.5, 0.3))
    else:
        caption(c, ['...but he got so nervous,', 'he curled into a ball!'], fade(t - 2.6, d - 2.6, 0.3, 0.5))

@scene(6.5)
def s_breathe(c, t, d, T):
    clouds(c, T)
    br = 1.0 + 0.06 * math.sin(max(0, t - 1.2) * 2.2) if t > 1.2 else 1.0
    if t < 1.0:
        pip(c, 280, GROUND + 80, 0.95, curl=1 - ease(t / 1.0) * 0.99)
    else:
        pip(c, 280, GROUND + 80, 0.95, blink=(t > 2.0 and t < 5.0), blush=0.5, mouth='small', breathe=br)
    bun(c, 830, GROUND + 80, 0.95, blink=blink_at(t, 0.7))
    caption(c, ['Pip took a big breath.', 'In... and out.'], fade(t, d))

@scene(5.5)
def s_hello(c, t, d, T):
    clouds(c, T)
    pip(c, 280, GROUND + 80, 0.95, blink=blink_at(t), blush=0.6, mouth='open' if 0.6 < t < 2.2 else 'smile',
        wave=0.4 + 0.3 * math.sin(t * 5))
    bun(c, 830, GROUND + 80, 0.95, blink=blink_at(t, 1.2))
    ba = ease((t - 0.5) / 0.4)
    if ba > 0:
        bubble(c, 90, 900, 400, 150, 260, 1, 'h-hello', 64, ba)
    caption(c, ['"H-hello," said Pip,', 'in a tiny voice.'], fade(t, d))

@scene(6.0)
def s_reply(c, t, d, T):
    clouds(c, T)
    hop = abs(math.sin(t * 6)) * 45 if t < 1.2 else 0
    pip(c, 280, GROUND + 80, 0.95, blink=blink_at(t, 1), blush=0.3, mouth='smile')
    bun(c, 830, GROUND + 80, 0.95, blink=blink_at(t), hop=hop, mouth='open' if 0.4 < t < 2.0 else 'smile')
    ba = ease((t - 0.4) / 0.4)
    if ba > 0:
        bubble(c, 560, 780, 450, 150, 760, -1, 'Hello!', 72, ba)
    for i in range(3):
        ht = t - 1.5 - i * 0.6
        if ht > 0:
            heart(c, 540 + (i - 1) * 90 + math.sin(ht * 3) * 20, 1080 - ht * 120, 0.9, max(0, 1 - ht / 3))
    caption(c, ['"Hello!" said Bun.', '"Want to play?"'], fade(t, d))

@scene(6.0)
def s_play(c, t, d, T):
    clouds(c, T)
    ph = t * 4.0
    px = 260 + 110 * math.sin(t * 1.3)
    pip(c, px, GROUND + 80 - abs(math.sin(ph)) * 70, 0.9, blink=blink_at(t), mouth='open', blush=0.3)
    bun(c, px + 430, GROUND + 80, 0.9, blink=blink_at(t, 1), hop=abs(math.sin(ph + 1.2)) * 110, mouth='open')
    caption(c, ['And they played', 'all afternoon!'], fade(t, d))

@scene(6.5)
def s_lesson(c, t, d, T):
    clouds(c, T)
    pip(c, 330, GROUND + 80, 0.9, blink=blink_at(t), mouth='smile', blush=0.3)
    bun(c, 790, GROUND + 80, 0.9, blink=blink_at(t, 1.3))
    for i in range(4):
        ht = (t * 0.8 + i * 0.9) % 3.6
        heart(c, 300 + i * 160, 1000 - ht * 90, 0.7, max(0, 1 - ht / 3.6) * fade(t, d))
    a = fade(t, d, 0.6, 0.6)
    caption(c, ['Saying hello is', 'a little bit brave.', 'And that\'s enough.'], a, y0=240, size=84)
    c.save()
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(54); txt = 'Pocket Stories'; e = c.text_extents(txt)
    c.move_to((W - e[2]) / 2 - e[0], 1850); c.set_source_rgba(1, 1, 1, a); c.show_text(txt)
    c.restore()

def starts():
    out, acc = [], 0.0
    for f, d in SCENES:
        out.append(acc); acc += d
    return out, acc

BG = None
def render_frame(i, t):
    global BG
    if BG is None:
        BG = make_background()
    f, d = SCENES[i]
    st, _ = starts()
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()
    f(c, t, d, st[i] + t)
    # gentle fade in from black at start and to black at end
    if i == 0 and t < 0.4:
        c.set_source_rgba(0, 0, 0, 1 - t / 0.4); c.paint()
    if i == len(SCENES) - 1 and d - t < 0.8:
        c.set_source_rgba(0, 0, 0, 1 - (d - t) / 0.8); c.paint()
    return s
