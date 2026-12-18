import math, cairocffi as cairo
import scene
from scene import pip, bun, heart, rgb

def title(c, lines, cx, y0, size, lh):
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    for i, (txt, col) in enumerate(lines):
        e = c.text_extents(txt)
        x = cx - e[2] / 2 - e[0]; y = y0 + i * lh
        c.move_to(x, y); c.text_path(txt)
        c.set_source_rgb(*rgb('#4a2f6b')); c.set_line_width(size * 0.2); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve(); c.set_source_rgb(*rgb(col)); c.fill()

def glow(c, x, y, r):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, 1, 1, 0.9, 0.85); g.add_color_stop_rgba(1, 1, 1, 0.9, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def badge(c, x, y, txt, size):
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size); e = c.text_extents(txt)
    w, h = e[2] + size * 1.1, size * 1.55; r = h / 2
    c.new_sub_path(); c.arc(x + r, y + r, r, math.pi / 2, 3 * math.pi / 2); c.arc(x + w - r, y + r, r, -math.pi / 2, math.pi / 2); c.close_path()
    c.set_source_rgb(*rgb('#ff6f91')); c.fill()
    c.move_to(x + (w - e[2]) / 2 - e[0], y + h / 2 - e[3] / 2 - e[1]); c.set_source_rgb(1, 1, 1); c.show_text(txt)

bg = scene.make_background()

# vertical cover 1080x1920
s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1920); c = cairo.Context(s)
c.set_source_surface(bg); c.paint()
glow(c, 540, 1250, 620)
pip(c, 330, 1640, 1.55, mouth='smile', blush=0.6, wave=0.0)
bun(c, 820, 1640, 1.3, mouth='open')
for hx, hy, hs in [(560, 900, 1.3), (470, 1010, 0.9), (650, 1030, 0.8)]:
    heart(c, hx, hy, hs, 0.95)
title(c, [('Pip Says', '#ffffff'), ('HELLO!', '#ffe27a')], 540, 380, 175, 200)
badge(c, 330, 640, 'Bedtime Story', 56)
s.write_to_png('cover_vertical.png')

# landscape 1280x720
s2 = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720); c = cairo.Context(s2)
c.save(); c.scale(1280 / 1080, 1280 / 1080); c.translate(0, -930); c.set_source_surface(bg); c.paint(); c.restore()
glow(c, 900, 480, 420)
pip(c, 760, 700, 0.95, mouth='smile', blush=0.6, wave=0.0)
bun(c, 1120, 700, 0.8, mouth='open')
heart(c, 960, 250, 0.9, 0.95)
title(c, [('Pip Says', '#ffffff'), ('HELLO!', '#ffe27a')], 330, 250, 130, 160)
badge(c, 150, 430, 'Bedtime Story', 44)
s2.write_to_png('thumb_16x9.png')
print('ok')
