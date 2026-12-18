"""Thumbnails for episode 2 -> thumbnails/cover_vertical.png and thumbnails/thumb_16x9.png.
Thumbnail text deliberately differs from the title (yt-package rule)."""
import math, os, sys
import cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene
from scene import drizzle, rain, picnic, rgb, GROUND

def title(c, lines, cx, y0, size, lh):
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    for i, (txt, col) in enumerate(lines):
        e = c.text_extents(txt)
        c.move_to(cx - e[2] / 2 - e[0], y0 + i * lh); c.text_path(txt)
        c.set_source_rgb(*rgb('#4a2f6b')); c.set_line_width(size * 0.2); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve(); c.set_source_rgb(*rgb(col)); c.fill()

def badge(c, x, y, txt, size):
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size); e = c.text_extents(txt)
    w, h = e[2] + size * 1.1, size * 1.55; r = h / 2
    c.new_sub_path(); c.arc(x + r, y + r, r, math.pi / 2, 3 * math.pi / 2); c.arc(x + w - r, y + r, r, -math.pi / 2, math.pi / 2); c.close_path()
    c.set_source_rgb(*rgb('#ff6f91')); c.fill()
    c.move_to(x + (w - e[2]) / 2 - e[0], y + h / 2 - e[3] / 2 - e[1]); c.set_source_rgb(1, 1, 1); c.show_text(txt)

out = os.path.join(HERE, 'thumbnails'); os.makedirs(out, exist_ok=True)
bg = scene.make_background()

# vertical 1080x1920: close-up of Drizzle raining on the picnic
s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1920); c = cairo.Context(s)
c.set_source_surface(bg); c.paint()
c.save(); c.translate(540, 1500); c.scale(1.12, 1.12); c.translate(-540, -1500)
picnic(c, 1.0, soggy=0.6, surprised=True)
c.restore()
rain(c, 220, 860, 1080, 1600, 0.37, n=44, speed=900)
drizzle(c, 540, 950, 1.35, 'oops')
title(c, [('OOPS,', '#ffffff'), ('RAIN!', '#ffe27a')], 540, 360, 190, 210)
badge(c, 330, 620, 'Bedtime Story', 56)
s.write_to_png(os.path.join(out, 'cover_vertical.png'))

# landscape 1280x720
s2 = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720); c = cairo.Context(s2)
c.save(); c.scale(1280 / 1080, 1280 / 1080); c.translate(0, -930); c.set_source_surface(bg); c.paint(); c.restore()
c.save(); c.translate(900, 560); c.scale(0.62, 0.62); c.translate(-540, -1520)
picnic(c, 1.0, soggy=0.6, surprised=True)
rain(c, 260, 820, 1000, 1600, 0.37, n=40)
drizzle(c, 540, 900, 1.2, 'oops')
c.restore()
title(c, [('OOPS,', '#ffffff'), ('RAIN!', '#ffe27a')], 320, 260, 150, 165)
badge(c, 150, 440, 'Bedtime Story', 44)
s2.write_to_png(os.path.join(out, 'thumb_16x9.png'))
print('ok')
