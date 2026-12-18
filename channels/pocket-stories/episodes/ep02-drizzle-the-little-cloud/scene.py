"""Episode 2: Drizzle the Little Cloud."""
import math, os, sys
import cairocffi as cairo

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
from park import (W, H, FPS, GROUND, ease, rgb, fade, make_background, cloud, pip, bun, heart,
                  bubble, caption, blink_at, clouds)

# ---------- new drawing ----------
def drizzle(c, x, y, s=1.0, mood='happy', blink=False, t=0.0, tear=0.0, squeeze=0.0):
    """Drizzle the little cloud, centred at (x, y)."""
    c.save(); c.translate(x, y); c.scale(s * (1 + 0.04 * squeeze), s * (1 - 0.05 * squeeze))
    puffs = [(-150, 20, 85), (-70, -45, 105), (40, -70, 120), (140, -20, 95), (175, 45, 70),
             (-175, 60, 60), (0, 40, 120), (100, 60, 90), (-90, 60, 90)]
    # soft shadow underneath
    c.set_source_rgba(*rgb('#b9c7da'), 1)
    for px, py, r in puffs:
        c.arc(px + 6, py + 14, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#ffffff'))
    for px, py, r in puffs:
        c.arc(px, py, r, 0, 2 * math.pi); c.fill()
    # face
    c.set_source_rgb(*rgb('#2b1a10'))
    for ex in (-55, 55):
        if blink:
            c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.arc(ex, 0, 16, 0.3, math.pi - 0.3); c.stroke()
        else:
            c.save(); c.translate(ex, 0); c.scale(0.85, 1.0); c.arc(0, 0, 20, 0, 2 * math.pi); c.restore(); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(ex + 6, -7, 6.5, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*rgb('#2b1a10'))
    c.set_source_rgba(*rgb('#ff8fa3'), 0.55)
    for ex in (-95, 95):
        c.save(); c.translate(ex, 35); c.scale(1.3, 0.8); c.arc(0, 0, 22, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#2b1a10')); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == 'happy':
        c.arc(0, 30, 26, 0.35, math.pi - 0.35); c.stroke()
    elif mood == 'sad':
        c.arc(0, 70, 22, math.pi + 0.5, 2 * math.pi - 0.5); c.stroke()
        # eyebrows tilted up in the middle
        c.move_to(-80, -38); c.line_to(-35, -48); c.stroke()
        c.move_to(80, -38); c.line_to(35, -48); c.stroke()
    elif mood == 'oops':
        c.save(); c.translate(0, 45); c.scale(1.0, 1.2); c.arc(0, 0, 13, 0, 2 * math.pi); c.restore(); c.fill()
    elif mood == 'focus':
        c.move_to(-16, 42); c.line_to(16, 42); c.stroke()
    if tear > 0:
        ty = 30 + tear * 70
        c.set_source_rgba(*rgb('#6cc3f0'), max(0, 1 - tear * 0.6))
        c.move_to(-62, ty - 22); c.curve_to(-50, ty - 5, -48, ty + 10, -62, ty + 10)
        c.curve_to(-76, ty + 10, -74, ty - 5, -62, ty - 22); c.fill()
    c.restore()

def rain(c, x0, x1, ytop, ybot, t, n=26, a=1.0, speed=900):
    c.save()
    c.set_source_rgba(*rgb('#6cc3f0'), 0.85 * a)
    span = ybot - ytop
    for k in range(n):
        x = x0 + ((k * 137.5) % (x1 - x0))
        ph = (k * 0.618) % 1
        y = ytop + ((t * speed + ph * span) % span)
        c.move_to(x, y - 18); c.curve_to(x + 7, y - 4, x + 7, y + 6, x, y + 6)
        c.curve_to(x - 7, y + 6, x - 7, y - 4, x, y - 18); c.fill()
    c.restore()

def blanket(c, x, y, w, h, soggy=0.0):
    c.save(); c.translate(x, y)
    c.scale(1, 0.38)
    c.new_sub_path(); c.rectangle(-w / 2, -h / 2, w, h)
    c.clip()
    n = 8
    for i in range(n):
        for j in range(n):
            col = '#ff7b7b' if (i + j) % 2 == 0 else '#ffffff'
            c.set_source_rgb(*rgb(col))
            c.rectangle(-w / 2 + i * w / n, -h / 2 + j * h / n, w / n + 1, h / n + 1); c.fill()
    if soggy > 0:
        c.set_source_rgba(*rgb('#6cc3f0'), 0.25 * soggy); c.paint()
    c.restore()

def sandwich(c, x, y, s, soggy=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-40, 20); c.line_to(40, 20); c.line_to(0, -45); c.close_path()
    c.set_source_rgb(*rgb('#f3d29a')); c.fill_preserve()
    c.set_source_rgb(*rgb('#c9a066')); c.set_line_width(5); c.stroke()
    c.set_source_rgb(*rgb('#8fd16a')); c.rectangle(-34, 14, 68, 6); c.fill()
    if soggy > 0:
        for k, (dx, dy) in enumerate([(-15, -5), (10, 0), (0, -25)]):
            c.set_source_rgba(*rgb('#6cc3f0'), 0.8 * soggy); c.arc(dx, dy, 6, 0, 2 * math.pi); c.fill()
    c.restore()

def flower(c, x, y, h, droop, col, s=1.0):
    """A garden flower rooted at (x, y). droop 0 = standing tall, 1 = wilted."""
    c.save(); c.translate(x, y); c.scale(s, s)
    bend = droop * 1.1
    tx, ty = math.sin(bend) * h * 0.7, -h * (1 - 0.35 * droop)
    c.set_source_rgb(*rgb('#4f9a43')); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 0); c.curve_to(0, -h * 0.5, tx * 0.3, ty * 0.9, tx, ty); c.stroke()
    # leaf
    c.save(); c.translate(0, -h * 0.35); c.rotate(-0.6 + droop * 0.9)
    c.save(); c.scale(1.0, 0.45); c.arc(32, 0, 32, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*rgb('#6dbf5a')); c.fill(); c.restore()
    # head
    c.save(); c.translate(tx, ty); c.rotate(bend * 1.2)
    pale = droop * 0.55
    r0, g0, b0 = rgb(col)
    pr = (r0 + (0.75 - r0) * pale, g0 + (0.7 - g0) * pale, b0 + (0.6 - b0) * pale)
    for k in range(6):
        a = k * math.pi / 3
        c.set_source_rgb(*pr)
        c.save(); c.translate(26 * math.cos(a), 26 * math.sin(a)); c.rotate(a); c.scale(1.0, 0.7)
        c.arc(0, 0, 22, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#f4b63f')); c.arc(0, 0, 18, 0, 2 * math.pi); c.fill()
    # little face
    c.set_source_rgb(*rgb('#5a3a10'))
    for ex in (-6, 6):
        c.arc(ex, -2, 2.6, 0, 2 * math.pi); c.fill()
    c.set_line_width(2.5)
    if droop > 0.5:
        c.arc(0, 10, 5, math.pi + 0.5, 2 * math.pi - 0.5); c.stroke()
    else:
        c.arc(0, 3, 6, 0.4, math.pi - 0.4); c.stroke()
    c.restore()
    c.restore()

def rainbow(c, cx, cy, r, a):
    if a <= 0: return
    c.save()
    cols = ['#ff7b7b', '#ffb36b', '#ffe27a', '#8fd16a', '#6cc3f0', '#9b8cf0']
    for i, col in enumerate(cols):
        c.set_source_rgba(*rgb(col), 0.85 * a)
        c.set_line_width(34)
        c.arc(cx, cy, r - i * 34, math.pi, 2 * math.pi); c.stroke()
    c.restore()

def wet_ground(c, x0, x1, y, a):
    if a <= 0: return
    c.save(); c.set_source_rgba(*rgb('#4a8f5a'), 0.25 * a)
    c.save(); c.translate((x0 + x1) / 2, y); c.scale((x1 - x0) / 2, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.fill(); c.restore()

GARDEN = [(230, 230, '#ff9ec7'), (360, 280, '#ffd166'), (480, 240, '#c3a6ff'), (610, 290, '#ff9ec7'),
          (740, 250, '#ffd166'), (860, 230, '#c3a6ff')]

def garden(c, droop):
    for i, (gx, gh, col) in enumerate(GARDEN):
        flower(c, gx, GROUND + 160, gh, droop, col, 1.1)

# ---------- scenes ----------
SCENES = []
def scene(d):
    def deco(f):
        SCENES.append((f, d)); return f
    return deco

def bob(t, amp=10, sp=1.6):
    return math.sin(t * sp) * amp

@scene(4.5)
def s_title(c, t, d, T):
    clouds(c, T)
    drizzle(c, 540, 1180 + bob(t), 1.25, 'happy', blink_at(t))
    a = fade(t, d, 0.6, 0.5)
    c.save()
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for txt, sz, yy in [('Drizzle the', 120, 380), ('Little Cloud', 120, 520)]:
        c.set_font_size(sz); e = c.text_extents(txt)
        c.move_to((W - e[2]) / 2 - e[0], yy); c.text_path(txt)
        c.set_source_rgba(*rgb('#4a2f6b'), a); c.set_line_width(22); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
        c.set_source_rgba(1, 1, 1, a); c.fill()
    c.set_font_size(52); txt = 'Pocket Stories'; e = c.text_extents(txt)
    c.move_to((W - e[2]) / 2 - e[0], 640); c.set_source_rgba(*rgb('#4a2f6b'), a); c.show_text(txt)
    c.restore()

@scene(6.0)
def s_intro(c, t, d, T):
    clouds(c, T)
    drizzle(c, 540 + math.sin(t * 0.8) * 60, 1050 + bob(t), 1.15, 'happy', blink_at(t, 1))
    caption(c, ['High up in the sky', 'lived a little cloud', 'named Drizzle.'], fade(t, d))

@scene(6.0)
def s_loves(c, t, d, T):
    clouds(c, T)
    sq = max(0, math.sin(t * 6)) if t > 1.5 else 0
    drizzle(c, 540, 1000 + bob(t), 1.15, 'happy', blink_at(t, 2), squeeze=sq)
    if t > 1.6:
        rain(c, 380, 700, 1120, GROUND + 260, t, n=18, a=ease((t - 1.6) / 0.4))
    caption(c, ['Drizzle loved to rain.', 'Pitter, patter, pitter!'], fade(t, d))

def picnic(c, t, soggy=0.0, surprised=False):
    blanket(c, 540, GROUND + 150, 640, 330, soggy)
    sandwich(c, 480, GROUND + 140, 0.9, soggy)
    sandwich(c, 600, GROUND + 150, 0.9, soggy)
    pip(c, 250, GROUND + 140, 0.8, blink=blink_at(t), mouth='open' if surprised else 'smile', blush=0.4 if surprised else 0.2)
    bun(c, 850, GROUND + 140, 0.8, blink=blink_at(t, 1.4), mouth='open' if surprised else 'smile', ear=0.25 if surprised else 0)

@scene(6.0)
def s_picnic(c, t, d, T):
    clouds(c, T)
    k = ease(t / 3.0)
    drizzle(c, 1300 - 760 * k, 850 + bob(t), 0.95, 'happy', blink_at(t))
    picnic(c, t)
    caption(c, ['One sunny day, Pip and Bun', 'were having a picnic.'], fade(t, d))

@scene(6.5)
def s_oops(c, t, d, T):
    clouds(c, T)
    raining = t > 0.8
    drizzle(c, 540, 850 + bob(t), 0.95, 'oops' if t > 2.2 else 'happy', blink_at(t), squeeze=max(0, math.sin(t * 7)) if raining else 0)
    soggy = ease((t - 1.0) / 2.0)
    picnic(c, t, soggy, surprised=t > 1.6)
    if raining:
        rain(c, 300, 790, 950, GROUND + 160, t, n=40, a=ease((t - 0.8) / 0.4))
    caption(c, ['Oops! Drizzle rained', 'right on their sandwiches!'], fade(t, d))

@scene(6.0)
def s_sad(c, t, d, T):
    clouds(c, T)
    drift = ease(t / 5.0) * 220
    drizzle(c, 540 + drift, 900 + bob(t, 6, 1.0), 0.95, 'sad', blink=(1.5 < t < 1.8), tear=((t - 1.2) / 2.0) % 1 if t > 1.2 else 0)
    c.save(); c.translate(0, 40); c.scale(1, 1)
    picnic(c, t, 1.0)
    c.restore()
    caption(c, ['Drizzle felt so sad.', 'A little tear rolled down.'], fade(t, d))

@scene(6.5)
def s_thirsty(c, t, d, T):
    clouds(c, T)
    drizzle(c, 540 + (1 - ease(t / 2.0)) * 300, 820 + bob(t), 0.95, 'sad' if t < 3.2 else 'happy', blink_at(t, 0.5))
    wob = math.sin(t * 2) * 0.03
    garden(c, 0.85 + wob)
    ba = ease((t - 3.5) / 0.3)
    if ba > 0:
        bubble(c, 250, 1120, 580, 140, 480, -1, 'We\'re so thirsty!', 54, ba)
    caption(c, ['Then Drizzle heard', 'tiny voices from the garden.'], fade(t, d))

@scene(6.5)
def s_water(c, t, d, T):
    clouds(c, T)
    drizzle(c, 540, 820 + bob(t), 0.95, 'focus' if t < 4 else 'happy', blink_at(t, 1.1), squeeze=max(0, math.sin(t * 4)) * 0.6)
    rain(c, 200, 880, 920, GROUND + 120, t, n=24, a=ease(t / 0.5), speed=700)
    wet_ground(c, 150, 930, GROUND + 165, ease(t / 3))
    garden(c, 0.85 * (1 - ease((t - 1.5) / 3.5)))
    caption(c, ['So Drizzle rained gently,', 'gently on the flowers.'], fade(t, d))

@scene(6.5)
def s_rainbow(c, t, d, T):
    clouds(c, T)
    rainbow(c, 540, 1240, 520, ease((t - 0.8) / 1.5))
    drizzle(c, 540, 820 + bob(t), 0.95, 'happy', blink_at(t, 0.3))
    garden(c, 0.0 + math.sin(t * 3) * 0.04)
    for i in range(3):
        ht = t - 2.0 - i * 0.5
        if ht > 0:
            heart(c, 400 + i * 140 + math.sin(ht * 3) * 20, 1150 - ht * 110, 0.8, max(0, 1 - ht / 3))
    caption(c, ['The flowers stood up tall...', 'and out came a rainbow!'], fade(t, d))

@scene(7.0)
def s_lesson(c, t, d, T):
    clouds(c, T)
    rainbow(c, 540, 1240, 520, 1.0)
    drizzle(c, 540, 820 + bob(t), 0.95, 'happy', blink_at(t))
    garden(c, math.sin(t * 3) * 0.04)
    a = fade(t, d, 0.6, 0.6)
    caption(c, ['Everyone has something', 'special to give. It just', 'needs the right time.'], a, y0=230, size=80)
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
    if i == 0 and t < 0.4:
        c.set_source_rgba(0, 0, 0, 1 - t / 0.4); c.paint()
    if i == len(SCENES) - 1 and d - t < 0.8:
        c.set_source_rgba(0, 0, 0, 1 - (d - t) / 0.8); c.paint()
    return s
