"""Episode 5: Milo the Turtle. Lesson: little steps add up; keep going and you'll get there."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
import cairocffi as cairo
from park import W, H, FPS, GROUND, ease, rgb, fade, cloud, pip, bun, heart, bubble, caption, blink_at, clouds
from story import Story, title_card, lesson_card, outlined

X0, X1, YB, YT = 0, 560, 1700, 1250   # hill: foot (X0, YB) up to the top plateau (X1, YT)

def hill_y(x):
    k = max(0.0, min(1.0, (x - X0) / (X1 - X0)))
    return YB - (YB - YT) * (k * k * (3 - 2 * k))

def hill_slope(x):
    return math.atan2(hill_y(x + 5) - hill_y(x - 5), 10)

def hill_background():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1300)
    g.add_color_stop_rgb(0, *rgb('#9fd8f5')); g.add_color_stop_rgb(1, *rgb('#fdf3dc'))
    c.set_source(g); c.paint()
    c.set_source_rgb(*rgb('#b5ddb0'))
    c.move_to(0, 1250); c.curve_to(300, 1150, 600, 1230, 1080, 1180); c.line_to(1080, H); c.line_to(0, H); c.close_path(); c.fill()
    # the big hill
    c.set_source_rgb(*rgb('#7cc46a'))
    c.move_to(0, YB + 10)
    for x in range(X0, W + 1, 10):
        c.line_to(x, hill_y(x))
    c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
    c.set_source_rgb(*rgb('#6db55c')); c.rectangle(0, YB + 20, W, H - YB); c.fill()
    # a tree on top
    c.set_source_rgb(*rgb('#8a6a4a')); c.rectangle(1035, YT - 150, 24, 160); c.fill()
    c.set_source_rgb(*rgb('#5faa4f'))
    for dx, dy, r in [(0, -190, 90), (-60, -140, 65), (60, -140, 65)]:
        c.arc(1047 + dx, YT + dy, r, 0, 2 * math.pi); c.fill()
    random.seed(8)
    for _ in range(30):
        fx = random.uniform(30, 1050)
        fy = random.uniform(hill_y(fx) + 30, H - 30)
        col = random.choice(['#ffffff', '#ffd1e3', '#ffe27a', '#d9c8ff'])
        c.set_source_rgb(*rgb(col))
        for k in range(5):
            a = k * 2 * math.pi / 5
            c.arc(fx + 10 * math.cos(a), fy + 10 * math.sin(a), 8, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*rgb('#f4b63f')); c.arc(fx, fy, 6, 0, 2 * math.pi); c.fill()
    return s

S = Story(hill_background)
SCENES, starts, render_frame = S.SCENES, S.starts, S.render_frame

def milo(c, x, s=1.0, step=0.0, mood='happy', blink=False, tilt=True, y=None):
    """Milo the turtle standing on the hill at x (facing right). step: walk phase."""
    y = hill_y(x) if y is None else y
    c.save(); c.translate(x, y)
    if tilt: c.rotate(hill_slope(x))
    c.scale(s, s)
    sw = math.sin(step * math.pi * 2)
    # legs
    c.set_source_rgb(*rgb('#7fbf5a'))
    for lx, ph in ((-60, 0), (-20, math.pi), (35, math.pi), (70, 0)):
        off = math.sin(step * math.pi * 2 + ph) * 10
        c.save(); c.translate(lx + off, -18); c.scale(0.8, 1.1); c.arc(0, 0, 20, 0, 2 * math.pi); c.restore(); c.fill()
    # head
    hx, hy = 125 + sw * 3, -70
    c.save(); c.translate(hx - 30, hy + 20); c.rotate(-0.4); c.scale(1.3, 0.7); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*rgb('#8ccb64')); c.fill()
    c.arc(hx, hy, 45, 0, 2 * math.pi); c.fill()
    # eye
    c.set_source_rgb(*rgb('#2b1a10'))
    if blink:
        c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(hx + 12, hy - 10, 11, 0.3, math.pi - 0.3); c.stroke()
    else:
        c.save(); c.translate(hx + 12, hy - 10); c.scale(0.85, 1); c.arc(0, 0, 13, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(hx + 16, hy - 15, 4.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*rgb('#ff8fa3'), 0.5); c.arc(hx + 18, hy + 14, 10, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rgb('#2b1a10')); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == 'happy':
        c.arc(hx + 26, hy + 6, 11, 0.4, math.pi - 0.6); c.stroke()
    elif mood == 'sad':
        c.arc(hx + 26, hy + 22, 9, math.pi + 0.6, 2 * math.pi - 0.4); c.stroke()
        c.move_to(hx + 2, hy - 32); c.line_to(hx + 24, hy - 26); c.stroke()
    elif mood == 'determined':
        c.move_to(hx + 18, hy + 12); c.line_to(hx + 36, hy + 10); c.stroke()
        c.move_to(hx - 2, hy - 30); c.line_to(hx + 24, hy - 22); c.stroke()
    elif mood == 'open':
        c.save(); c.translate(hx + 28, hy + 12); c.scale(1, 1.2); c.arc(0, 0, 8, 0, 2 * math.pi); c.restore(); c.fill()
    # shell
    c.set_source_rgb(*rgb('#3f8a55'))
    c.save(); c.translate(0, -60); c.scale(1.25, 0.95); c.arc(0, 0, 85, math.pi, 2 * math.pi); c.close_path(); c.restore(); c.fill()
    c.set_source_rgb(*rgb('#2f6e43')); c.set_line_width(5)
    for px, py, r in [(-45, -95, 26), (10, -112, 28), (62, -92, 24), (-75, -60, 18), (85, -58, 16)]:
        c.save(); c.translate(px, py)
        c.move_to(r, 0)
        for k in range(1, 7):
            a = k * math.pi / 3; c.line_to(r * math.cos(a), r * math.sin(a))
        c.close_path(); c.restore(); c.stroke()
    c.set_source_rgb(*rgb('#d8c17a')); c.rectangle(-108, -64, 216, 12); c.fill()
    c.restore()

def on_hill(x):
    return x, hill_y(x)

def sky_clip(c):
    c.move_to(0, 0); c.line_to(W, 0); c.line_to(W, hill_y(W))
    for x in range(W, -1, -10):
        c.line_to(x, hill_y(x))
    c.close_path(); c.clip()

def sunset(c, a):
    if a <= 0: return
    c.save(); sky_clip(c)
    g = cairo.LinearGradient(0, 0, 0, 1300)
    g.add_color_stop_rgba(0, *rgb('#6a5bb0'), 0.75 * a); g.add_color_stop_rgba(0.55, *rgb('#ff8a7a'), 0.6 * a)
    g.add_color_stop_rgba(1, *rgb('#ffcf7a'), 0.5 * a)
    c.set_source(g); c.rectangle(0, 0, W, 1300); c.fill()
    y = 1000 + 260 * a
    c.set_source_rgba(*rgb('#ffb347'), a); c.arc(540, y, 110, 0, 2 * math.pi); c.fill()
    # re-draw the far hill edge over the sun so it sets behind it
    c.set_source_rgba(*rgb('#b5ddb0'), 1)
    c.move_to(0, 1250); c.curve_to(300, 1150, 600, 1230, 1080, 1180); c.line_to(1080, 1300); c.line_to(0, 1300); c.close_path(); c.fill()
    c.restore()

def pip_left(c, x, y, s, **kw):
    c.save(); c.translate(x, 0); c.scale(-1, 1); c.translate(-x, 0); pip(c, x, y, s, **kw); c.restore()

def top_friends(c, t, cheer=False, pip_too=True):
    bun(c, 1000, YT + 5, 0.62, blink=blink_at(t, 1), hop=abs(math.sin(t * 6 + 1)) * 30 if cheer else 0, mouth='open' if cheer else 'smile')
    if pip_too:
        pip_left(c, 880, YT + 15 - (abs(math.sin(t * 6)) * 25 if cheer else 0), 0.6, blink=blink_at(t, 0.5),
                 mouth='open' if cheer else 'smile', blush=0.3, wave=(0.5 + 0.4 * math.sin(t * 6)) if cheer else 0)

def walk_x(t, x_from, x_to, dur):
    return x_from + (x_to - x_from) * min(1, t / dur)

@S.scene(4.5)
def s_title(c, t, d, T):
    clouds(c, T)
    milo(c, 600, 1.25, step=t * 0.5, blink=blink_at(t), tilt=False, y=YT + 60)
    title_card(c, t, d, ['Milo the', 'Turtle'])

@S.scene(6.5)
def s_want(c, t, d, T):
    clouds(c, T)
    milo(c, 150, 0.9, blink=blink_at(t, 0.8), mood='happy')
    caption(c, ['Milo wanted to see', 'the sunset from the', 'top of Sunny Hill.'], fade(t, d))

@S.scene(5.5)
def s_bun(c, t, d, T):
    clouds(c, T)
    milo(c, 150, 0.9, blink=blink_at(t), mood='open' if t > 2 else 'happy')
    bx = walk_x(t, 230, 1000, 3.5)
    bun(c, bx, hill_y(bx) + 10, 0.7, blink=blink_at(t, 1), hop=abs(math.sin(t * 7)) * 90 * (t < 3.5))
    caption(c, ['Hop, hop! Bun hopped', 'all the way up,', 'fast as could be.'], fade(t, d))

@S.scene(6.0)
def s_steps(c, t, d, T):
    clouds(c, T)
    x = walk_x(t, 150, 260, d)
    milo(c, x, 0.9, step=t * 0.7, blink=blink_at(t), mood='happy')
    top_friends(c, t, pip_too=False)
    for k in range(3):
        a = ease((t - 0.8 - k * 1.5) / 0.3) * (1 - ease((t - 1.8 - k * 1.5) / 0.4))
        if a > 0: outlined(c, 'step', x + 40, hill_y(x) - 250 - k * 10, 70, fill='#ffffff', a=a)
    caption(c, ['Milo went step...', 'by step...', 'by step.'], fade(t, d))

@S.scene(6.5)
def s_tired(c, t, d, T):
    clouds(c, T)
    x = walk_x(t, 260, 295, 1.5)
    milo(c, x, 0.9, step=min(t, 1.5) * 0.7, blink=(t > 2.0 and (t % 2.0) < 0.25), mood='sad' if t > 1.6 else 'happy')
    top_friends(c, t, pip_too=False)
    ba = ease((t - 2.4) / 0.3)
    if ba > 0: bubble(c, 140, 1020, 440, 140, 330, 1, "I'm too slow...", 54, ba)
    caption(c, ['Halfway up, Milo felt tired.', '"I\'m too slow," he sighed.'], fade(t, d))

@S.scene(6.0)
def s_cheer(c, t, d, T):
    clouds(c, T)
    milo(c, 295, 0.9, blink=blink_at(t), mood='sad' if t < 2.2 else 'open')
    top_friends(c, t, cheer=True)
    ba = ease((t - 0.8) / 0.3)
    if ba > 0: bubble(c, 480, 900, 540, 140, 850, -1, 'You can do it, Milo!', 50, ba)
    caption(c, ['Then he heard his friends:', '"You can do it, Milo!"'], fade(t, d))

@S.scene(6.5)
def s_more(c, t, d, T):
    clouds(c, T)
    x = walk_x(t, 295, 530, d - 0.3)
    milo(c, x, 0.9, step=t * 0.9, blink=blink_at(t), mood='determined')
    top_friends(c, t, cheer=True)
    for k in range(3):
        a = ease((t - 0.6 - k * 1.8) / 0.3) * (1 - ease((t - 1.9 - k * 1.8) / 0.4))
        if a > 0: outlined(c, 'one more!', x + 30, hill_y(x) - 260, 72, fill='#ffe27a', a=a)
    caption(c, ['One more step.', 'And one more.', 'And one more!'], fade(t, d))

@S.scene(5.0)
def s_top(c, t, d, T):
    clouds(c, T)
    x = walk_x(t, 530, 590, 1.0)
    milo(c, x, 0.9, step=min(t, 1) * 0.6, blink=blink_at(t), mood='open' if t > 0.8 else 'determined')
    top_friends(c, t, cheer=True)
    random.seed(2)
    for k in range(28):
        ct = t - 0.8
        if ct <= 0: break
        cx = 760 + random.uniform(-300, 300); vy = random.uniform(300, 700)
        cy = YT - 300 - vy * ct + 400 * ct * ct
        c.set_source_rgb(*rgb(random.choice(['#ff6f91', '#ffe27a', '#6cc3f0', '#8fd16a', '#c3a6ff'])))
        c.save(); c.translate(cx + math.sin(ct * 5 + k) * 20, cy); c.rotate(ct * 4 + k); c.rectangle(-8, -4, 16, 8); c.restore(); c.fill()
    caption(c, ['Milo made it', 'to the top!'], fade(t, d))

@S.scene(6.5)
def s_sunset(c, t, d, T):
    sunset(c, ease(t / 3.0))
    milo(c, 590, 0.9, blink=blink_at(t), mood='happy', tilt=False, y=YT)
    top_friends(c, t)
    caption(c, ['Together, they watched', 'the sun go down.', 'It was beautiful.'], fade(t, d))

@S.scene(7.0)
def s_lesson(c, t, d, T):
    sunset(c, 1.0)
    milo(c, 590, 0.9, blink=blink_at(t), mood='happy', tilt=False, y=YT)
    top_friends(c, t)
    for i in range(3):
        ht = (t * 0.8 + i * 1.2) % 3.6
        heart(c, 650 + i * 120, YT - 250 - ht * 80, 0.6, max(0, 1 - ht / 3.6) * fade(t, d))
    lesson_card(c, t, d, ['Little steps add up.', 'Keep going, and', "you'll get there."])
