"""Episode 3: Bun's Last Carrot. Lesson: sharing makes everything a little bit sweeter."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
import cairocffi as cairo
from park import W, H, FPS, GROUND, ease, rgb, fade, make_background, pip, bun, heart, bubble, caption, blink_at, clouds
from story import Story, title_card, lesson_card, outlined

S = Story(make_background)
SCENES, starts, render_frame = S.SCENES, S.starts, S.render_frame

def carrot(c, x, y, s=1.0, rot=0.0, bite=0.0, half=None):
    """A carrot; half='top' or 'bottom' draws one piece after the snap."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    L = 150
    y0, y1 = (-L / 2, L / 2)
    if half == 'top': y1 = 5
    if half == 'bottom': y0 = 5
    w = lambda yy: 26 * (1 - (yy + L / 2) / L) + 4
    c.move_to(-w(y0), y0)
    for yy in range(int(y0), int(y1) + 1, 6):
        c.line_to(-w(yy), yy)
    for yy in range(int(y1), int(y0) - 1, -6):
        c.line_to(w(yy), yy)
    c.close_path()
    c.set_source_rgb(*rgb('#ff9a3c')); c.fill()
    c.set_source_rgb(*rgb('#e07b22')); c.set_line_width(4)
    for yy in (-30, 5, 35):
        if y0 < yy < y1:
            c.move_to(-w(yy) + 4, yy); c.line_to(-w(yy) + 14, yy + 4); c.stroke()
    if y0 <= -L / 2:
        c.set_source_rgb(*rgb('#5fb84a'))
        for a in (-0.5, 0, 0.5):
            c.save(); c.translate(0, -L / 2); c.rotate(a); c.save(); c.scale(0.35, 1)
            c.arc(0, -36, 34, 0, 2 * math.pi); c.restore(); c.fill(); c.restore()
    c.restore()

def basket(c, x, y, s, n):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(n):
        carrot(c, -60 + k * 40, -70, 0.7, -0.3 + k * 0.2)
    c.set_source_rgb(*rgb('#c98a4b'))
    c.move_to(-120, -40); c.line_to(120, -40); c.line_to(95, 60); c.line_to(-95, 60); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#a86d34')); c.set_line_width(6)
    for yy in (-15, 15, 40):
        c.move_to(-112 + (yy + 40) * 0.2, yy); c.line_to(112 - (yy + 40) * 0.2, yy); c.stroke()
    c.set_source_rgb(*rgb('#b37a3f')); c.set_line_width(12)
    c.save(); c.scale(1, 0.75); c.arc(0, -60, 115, math.pi * 1.05, math.pi * 1.95); c.restore(); c.stroke()
    c.restore()

def rumble(c, x, y, t, a):
    if a <= 0: return
    c.save(); c.set_source_rgba(*rgb('#4a2f6b'), 0.7 * a); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        r = 30 + k * 22 + (t * 40) % 22
        c.arc(x, y, r, -0.5, 0.5); c.stroke()
    c.restore()
    c.save(); c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(44)
    c.set_source_rgba(*rgb('#4a2f6b'), a); c.move_to(x + 30, y - 60 - math.sin(t * 8) * 6); c.show_text('grumble')
    c.restore()

def chew(t, sp=9):
    return 'open' if math.sin(t * sp) > 0 else 'smile'

@S.scene(4.5)
def s_title(c, t, d, T):
    clouds(c, T)
    bun(c, 540, GROUND + 80, 1.15, blink=blink_at(t))
    carrot(c, 395, GROUND - 140, 1.1, 0.5)
    title_card(c, t, d, ["Bun's Last", 'Carrot'])

@S.scene(6.0)
def s_loves(c, t, d, T):
    clouds(c, T)
    bun(c, 600, GROUND + 80, 1.15, blink=blink_at(t, 1), mouth=chew(t) if t > 1.5 else 'smile', hop=abs(math.sin(t * 3)) * 20)
    carrot(c, 445, GROUND - 150, 1.0, 0.45)
    caption(c, ['Bun loved carrots.', 'Crunchy, munchy carrots!'], fade(t, d))

@S.scene(6.5)
def s_count(c, t, d, T):
    clouds(c, T)
    n = 4 - min(3, int(max(0, t - 0.8) / 1.2))
    basket(c, 330, GROUND + 140, 1.1, n)
    bun(c, 760, GROUND + 80, 1.0, blink=blink_at(t), mouth=chew(t))
    caption(c, ['One... two... three!', 'Until just one', 'carrot was left.'], fade(t, d))

@S.scene(6.5)
def s_pip(c, t, d, T):
    clouds(c, T)
    k = ease(t / 2.5)
    px = -200 + 460 * k
    pip(c, px, GROUND + 80 - abs(math.sin(t * 6)) * 15 * (1 - k), 0.95, blink=blink_at(t), mouth='small', blush=0.3)
    rumble(c, px + 110, GROUND - 60, t, ease((t - 2.6) / 0.4))
    basket(c, 560, GROUND + 160, 0.8, 1)
    bun(c, 840, GROUND + 80, 0.95, blink=blink_at(t, 1), ear=0.15 * ease((t - 2.8) / 0.4))
    caption(c, ['Just then, Pip came by.', 'His tummy went', 'grumble, grumble.'], fade(t, d))

@S.scene(6.0)
def s_think(c, t, d, T):
    clouds(c, T)
    pip(c, 260, GROUND + 80, 0.95, blink=blink_at(t, 0.4), mouth='small', blush=0.3)
    look = math.sin(t * 2.2)
    bun(c, 820, GROUND + 80, 0.95, blink=blink_at(t))
    carrot(c, 640 + look * 30, GROUND - 10, 1.35, 0.35)
    # thought dots
    for k2 in range(3):
        a = ease((t - 1.5 - k2 * 0.4) / 0.3)
        c.set_source_rgba(1, 1, 1, a); c.arc(820 - k2 * 10, 1040 - k2 * 60, 14 + k2 * 8, 0, 2 * math.pi); c.fill()
    caption(c, ['Bun looked at her carrot.', 'Then she looked at Pip.'], fade(t, d))

@S.scene(6.0)
def s_snap(c, t, d, T):
    clouds(c, T)
    pip(c, 260, GROUND + 80, 0.95, blink=blink_at(t), mouth='small', blush=0.3)
    bun(c, 820, GROUND + 80, 0.95, blink=blink_at(t, 1), mouth='open' if 2.0 < t < 2.6 else 'smile')
    snap = ease((t - 2.2) / 0.3)
    if snap <= 0:
        carrot(c, 560, GROUND - 40, 1.4, 1.57)
    else:
        carrot(c, 560 - 50 * snap, GROUND - 40 - 25 * snap, 1.4, 1.57 + 0.3 * snap, half='top')
        carrot(c, 560 + 50 * snap, GROUND - 40 - 25 * snap, 1.4, 1.57 - 0.3 * snap, half='bottom')
        if t < 3.2:
            outlined(c, 'SNAP!', 560, GROUND - 200, 110, fill='#ffe27a', a=1 - ease((t - 2.7) / 0.5))
    caption(c, ['Bun had an idea.', 'Snap! She broke', 'the carrot in two.'], fade(t, d))

@S.scene(5.5)
def s_offer(c, t, d, T):
    clouds(c, T)
    k = ease((t - 0.3) / 1.2)
    pip(c, 260, GROUND + 80, 0.95, blink=blink_at(t), mouth='small' if t < 2.5 else 'smile', blush=0.3 + 0.3 * k)
    bun(c, 820 - 180 * k, GROUND + 80, 0.95, blink=blink_at(t, 1), mouth='open' if 0.8 < t < 2.4 else 'smile')
    carrot(c, 560 - 120 * k, GROUND - 40, 1.4, 1.87, half='top')
    carrot(c, 660 - 40 * k, GROUND - 20, 1.4, 1.27, half='bottom')
    ba = ease((t - 0.6) / 0.3)
    if ba > 0: bubble(c, 520, 900, 460, 150, 760, -1, 'Half for you!', 58, ba)
    caption(c, ['"Here, Pip.', 'Half for you!"'], fade(t, d))

@S.scene(5.5)
def s_thanks(c, t, d, T):
    clouds(c, T)
    pip(c, 300, GROUND + 80 - abs(math.sin(t * 5)) * 30 * (t < 1.4), 0.95, blink=blink_at(t, 0.6),
        mouth='open' if 0.5 < t < 2.0 else 'smile', blush=0.6, wave=0.5 + 0.4 * math.sin(t * 5))
    bun(c, 680, GROUND + 80, 0.95, blink=blink_at(t))
    carrot(c, 440, GROUND - 20, 1.35, 1.2, half='bottom')
    carrot(c, 560, GROUND - 20, 1.35, 1.9, half='top')
    ba = ease((t - 0.4) / 0.3)
    if ba > 0: bubble(c, 80, 900, 460, 150, 300, 1, 'Thank you, Bun!', 54, ba)
    for i in range(3):
        ht = t - 1.6 - i * 0.5
        if ht > 0: heart(c, 420 + i * 90, 1180 - ht * 110, 0.8, max(0, 1 - ht / 3))
    caption(c, ['"Thank you, Bun!"', 'said Pip.'], fade(t, d))

@S.scene(6.0)
def s_munch(c, t, d, T):
    clouds(c, T)
    pip(c, 320, GROUND + 80, 0.95, blink=blink_at(t), mouth=chew(t, 8), blush=0.4)
    bun(c, 720, GROUND + 80, 0.95, blink=blink_at(t, 1), mouth=chew(t + 0.3, 8))
    left = max(0.0, 1 - t / 5.5)
    c.save(); c.translate(460, GROUND - 20); c.scale(max(0.15, left), 1); carrot(c, 0, 0, 1.3, 1.2, half='bottom'); c.restore()
    c.save(); c.translate(590, GROUND - 20); c.scale(max(0.15, left), 1); carrot(c, 0, 0, 1.3, 1.9, half='top'); c.restore()
    caption(c, ['Crunch, munch!', 'It was the yummiest', 'carrot ever.'], fade(t, d))

@S.scene(7.0)
def s_lesson(c, t, d, T):
    clouds(c, T)
    pip(c, 330, GROUND + 80, 0.9, blink=blink_at(t), blush=0.3)
    bun(c, 790, GROUND + 80, 0.9, blink=blink_at(t, 1.3))
    for i in range(4):
        ht = (t * 0.8 + i * 0.9) % 3.6
        heart(c, 300 + i * 160, 1000 - ht * 90, 0.7, max(0, 1 - ht / 3.6) * fade(t, d))
    lesson_card(c, t, d, ['Sharing makes', 'everything a little', 'bit sweeter.'])
