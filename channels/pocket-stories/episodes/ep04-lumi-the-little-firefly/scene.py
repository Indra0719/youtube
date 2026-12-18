"""Episode 4: Lumi the Little Firefly. Lesson: even when you feel scared, you can still shine."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
import cairocffi as cairo
from park import W, H, FPS, GROUND, ease, rgb, fade, pip, heart, bubble, caption, blink_at
from story import Story, title_card, lesson_card, outlined

def night_background():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, GROUND)
    g.add_color_stop_rgb(0, *rgb('#1b1f4a')); g.add_color_stop_rgb(0.7, *rgb('#3b3f7a')); g.add_color_stop_rgb(1, *rgb('#6a5b9a'))
    c.set_source(g); c.paint()
    random.seed(11)
    for _ in range(90):
        x, y, r = random.uniform(0, W), random.uniform(0, 1050), random.uniform(1.5, 4)
        c.set_source_rgba(1, 1, 0.9, random.uniform(0.5, 1)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    # moon
    rg = cairo.RadialGradient(820, 360, 60, 820, 360, 220)
    rg.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.5); rg.add_color_stop_rgba(1, 1, 0.97, 0.8, 0)
    c.set_source(rg); c.arc(820, 360, 220, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#fff4c9')); c.arc(820, 360, 85, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3b3f7a')); c.arc(855, 335, 78, 0, 2 * math.pi); c.fill()
    # hills and trees in night colours
    c.set_source_rgb(*rgb('#2f5a4a'))
    c.move_to(0, 1180); c.curve_to(300, 1020, 600, 1120, 1080, 1060); c.line_to(1080, H); c.line_to(0, H); c.close_path(); c.fill()
    for tx, ty, r in [(150, 1090, 70), (240, 1070, 55), (930, 1060, 80)]:
        c.set_source_rgb(*rgb('#3a2e2a')); c.rectangle(tx - 10, ty, 20, 70); c.fill()
        c.set_source_rgb(*rgb('#264a3d'))
        for dx, dy, rr in [(0, -20, r), (-r * .6, 10, r * .7), (r * .6, 10, r * .7)]:
            c.arc(tx + dx, ty + dy, rr, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#3b6e55'))
    c.move_to(0, 1300); c.curve_to(350, 1250, 700, 1330, 1080, 1270); c.line_to(1080, H); c.line_to(0, H); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#356349')); c.rectangle(0, 1600, W, H - 1600); c.fill()
    return s

S = Story(night_background)
SCENES, starts, render_frame = S.SCENES, S.starts, S.render_frame

def glow(c, x, y, r, a):
    if a <= 0: return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, 1, 0.95, 0.55, 0.9 * a); g.add_color_stop_rgba(0.35, 1, 0.9, 0.4, 0.45 * a); g.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def lumi(c, x, y, s=1.0, light=1.0, mood='happy', blink=False, t=0.0, shake=0.0):
    """Lumi the firefly, facing left, centred on her body."""
    x += math.sin(t * 40) * shake * 4
    glow(c, x + 45 * s, y + 20 * s, 160 * s * (0.4 + light), light)
    c.save(); c.translate(x, y); c.scale(s, s)
    # wings (flutter)
    fl = 0.75 + 0.25 * math.sin(t * 30)
    c.set_source_rgba(0.85, 0.92, 1, 0.75)
    for dx, rot in ((-5, -0.6), (20, -0.25)):
        c.save(); c.translate(dx, -30); c.rotate(rot); c.scale(0.45, fl); c.arc(0, -40, 45, 0, 2 * math.pi); c.restore(); c.fill()
    # glowing tail
    c.set_source_rgb(*(rgb('#fff27a') if light > 0.3 else rgb('#b8b07a')))
    c.save(); c.translate(48, 18); c.scale(1.0, 0.85); c.arc(0, 0, 34, 0, 2 * math.pi); c.restore(); c.fill()
    # body + head
    c.set_source_rgb(*rgb('#5a4a8a'))
    c.save(); c.translate(12, 5); c.scale(1.2, 0.9); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#6d5ca8')); c.arc(-30, -12, 30, 0, 2 * math.pi); c.fill()
    # antennae
    c.set_source_rgb(*rgb('#5a4a8a')); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for ax in (-40, -24):
        c.move_to(ax, -38); c.curve_to(ax - 8, -60, ax - 18, -66, ax - 22, -72); c.stroke()
        c.arc(ax - 22, -74, 6, 0, 2 * math.pi); c.fill()
    # face
    c.set_source_rgb(1, 1, 1)
    c.arc(-40, -16, 10, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a1030'))
    if blink:
        c.set_line_width(4); c.arc(-40, -16, 7, 0.3, math.pi - 0.3); c.stroke()
    else:
        c.arc(-42, -16, 6, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(-40, -19, 2.2, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*rgb('#ff8fa3'), 0.7); c.arc(-28, -2, 7, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#1a1030')); c.set_line_width(3.5)
    if mood == 'happy':
        c.arc(-44, -2, 7, 0.3, math.pi - 0.3); c.stroke()
    elif mood == 'scared':
        c.move_to(-50, 2)
        for k in range(5): c.line_to(-50 + k * 4, 2 + (3 if k % 2 else -1))
        c.stroke()
    c.restore()

def leaf(c, x, y, s, lift=0.0):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.15 - lift * 0.5)
    c.set_source_rgb(*rgb('#3f8a55'))
    c.move_to(-150, 0); c.curve_to(-80, -110, 90, -110, 160, 0); c.curve_to(90, 50, -80, 50, -150, 0); c.fill()
    c.set_source_rgb(*rgb('#2f6e43')); c.set_line_width(5); c.move_to(-140, 0); c.line_to(150, 0); c.stroke()
    c.restore()
    c.save(); c.set_source_rgb(*rgb('#2f6e43')); c.set_line_width(9)
    c.move_to(x + 130 * s, y + 10); c.curve_to(x + 150 * s, y + 120, x + 120 * s, y + 200, x + 130 * s, GROUND + 200); c.stroke(); c.restore()

def friends(c, t, a=1.0):
    random.seed(4)
    for k in range(14):
        bx, by = random.uniform(60, 1020), random.uniform(700, 1250)
        x = bx + math.sin(t * 0.7 + k) * 40; y = by + math.cos(t * 0.9 + k * 1.3) * 30
        tw = 0.6 + 0.4 * math.sin(t * 3 + k * 2)
        glow(c, x, y, 45, a * tw)
        c.set_source_rgba(1, 0.97, 0.6, a * tw); c.arc(x, y, 7, 0, 2 * math.pi); c.fill()

def dim(c, a=0.35):
    c.set_source_rgba(*rgb('#141838'), a); c.paint()

def house(c, x, y, s, lit):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*rgb('#c98a5a')); c.rectangle(-90, -130, 180, 130); c.fill()
    c.set_source_rgb(*rgb('#d8574e'))
    c.move_to(-130, -120); c.line_to(0, -230); c.line_to(130, -120); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#6b4027')); c.rectangle(-30, -80, 60, 80); c.fill()
    c.set_source_rgba(1, 0.85, 0.45, lit); c.rectangle(35, -105, 40, 40); c.fill()
    c.restore()
    glow(c, x + 55 * s, y - 85 * s, 110 * s, lit * 0.8)

PATH = [(150 + k * 90, GROUND + 190 - math.sin(k * 0.6) * 25) for k in range(9)]

def path_stones(c, lit):
    for k, (px, py) in enumerate(PATH):
        a = max(0.0, min(1.0, lit * 9 - k))
        glow(c, px, py, 55, a * 0.6)
        c.set_source_rgb(*rgb('#7a7f8f') if a < 0.5 else rgb('#e9dcae'))
        c.save(); c.translate(px, py); c.scale(1.6, 0.6); c.arc(0, 0, 20, 0, 2 * math.pi); c.restore(); c.fill()

@S.scene(4.5)
def s_title(c, t, d, T):
    friends(c, T, 0.8)
    lumi(c, 540, 1150 + math.sin(t * 2) * 15, 2.4, 0.9, 'happy', blink_at(t), t)
    title_card(c, t, d, ['Lumi the Little', 'Firefly'], sub='#fff27a')

@S.scene(6.0)
def s_evening(c, t, d, T):
    friends(c, T, ease(t / 2.0))
    caption(c, ['When the sun went down,', 'all the fireflies came', 'out to glow.'], fade(t, d))

@S.scene(6.0)
def s_hiding(c, t, d, T):
    friends(c, T, 0.8)
    peek = ease((t - 1.0) / 1.0) * 0.6
    lumi(c, 540, 1395, 1.8, 0.05, 'scared', blink_at(t), t, shake=0.3)
    leaf(c, 560, 1370, 1.3, lift=peek)
    caption(c, ['But Lumi, the littlest firefly,', 'stayed hidden under a leaf.'], fade(t, d))

@S.scene(5.5)
def s_afraid(c, t, d, T):
    friends(c, T, 0.5)
    lumi(c, 540, 1200, 2.4, 0.05, 'scared', blink_at(t), t, shake=1.0)
    caption(c, ['Lumi was afraid', 'of the dark.'], fade(t, d))

@S.scene(6.5)
def s_pip(c, t, d, T):
    k = ease(t / 2.0)
    pip(c, -150 + 450 * k, GROUND + 100, 0.95, blink=blink_at(t), mouth='small', blush=0.2, look=-0.2 + 0.4 * math.sin(t * 1.5))
    dim(c)
    lumi(c, 860, 1180, 1.4, 0.05, 'scared', blink_at(t, 1), t, shake=0.2)
    caption(c, ['Then Lumi saw Pip.', 'He couldn\'t find', 'the path home.'], fade(t, d))

@S.scene(6.0)
def s_breath(c, t, d, T):
    pip(c, 300, GROUND + 100, 0.95, blink=blink_at(t), mouth='small', blush=0.2)
    dim(c)
    lumi(c, 700, 1180, 1.6, 0.05 + 0.2 * ease((t - 1) / 3), 'happy' if t > 3 else 'scared', blink=(1.4 < t < 3.8), t=t,
         shake=0.2 if t < 1.4 else 0)
    caption(c, ['Lumi wanted to help.', 'So she took', 'a big breath...'], fade(t, d))

@S.scene(5.5)
def s_shine(c, t, d, T):
    burst = ease((t - 0.3) / 0.6)
    pip(c, 300, GROUND + 100, 0.95, blink=blink_at(t), mouth='open' if t > 0.8 else 'small', blush=0.4)
    dim(c, 0.35 * (1 - burst * 0.6))
    glow(c, 700, 1180, 600 * burst, 0.6 * burst)
    lumi(c, 700, 1180, 1.6 + 0.2 * burst, 0.3 + 1.2 * burst, 'happy', blink_at(t), t)
    outlined(c, 'GLOW!', 700, 930, 110, fill='#fff27a', a=burst * (1 - ease((t - 3.5) / 0.8)))
    caption(c, ['...and glowed as bright', 'as she could!'], fade(t, d))

@S.scene(7.0)
def s_path(c, t, d, T):
    k = ease(t / 5.5)
    house(c, 985, GROUND + 150, 0.8, ease((t - 4.5) / 1.0))
    px, py = PATH[0][0] + (PATH[-3][0] - PATH[0][0]) * k, GROUND + 100
    pip(c, px, py - abs(math.sin(t * 6)) * 12, 0.75, blink=blink_at(t), mouth='smile', blush=0.3)
    dim(c, 0.25)
    path_stones(c, ease(t / 4.0))
    lumi(c, px + 150, 1150 + math.sin(t * 3) * 20, 1.2, 1.1, 'happy', blink_at(t, 1), t)
    caption(c, ["Lumi's light lit up", 'the path, all the', 'way to Pip\'s house.'], fade(t, d))

@S.scene(6.0)
def s_thanks(c, t, d, T):
    house(c, 760, GROUND + 150, 1.1, 1.0)
    pip(c, 330, GROUND + 110, 0.95, blink=blink_at(t), mouth='open' if 0.4 < t < 1.8 else 'smile', blush=0.6,
        wave=0.5 + 0.4 * math.sin(t * 5))
    dim(c, 0.2)
    path_stones(c, 1.0)
    lumi(c, 560, 1120 + math.sin(t * 3) * 20, 1.3, 1.1, 'happy', blink_at(t, 1), t)
    ba = ease((t - 0.4) / 0.3)
    if ba > 0: bubble(c, 90, 900, 460, 150, 300, 1, 'Thank you, Lumi!', 52, ba)
    for i in range(3):
        ht = t - 1.8 - i * 0.5
        if ht > 0: heart(c, 440 + i * 90, 1100 - ht * 100, 0.8, max(0, 1 - ht / 3))
    caption(c, ['"Thank you, Lumi!"', 'said Pip.'], fade(t, d))

@S.scene(7.0)
def s_lesson(c, t, d, T):
    friends(c, T, 1.0)
    lumi(c, 540, 1250 + math.sin(t * 2) * 15, 2.2, 1.1, 'happy', blink_at(t), t)
    lesson_card(c, t, d, ['Even when you', 'feel scared,', 'you can still shine.'])
