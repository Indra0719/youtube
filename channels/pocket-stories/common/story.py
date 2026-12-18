"""Story scaffolding shared by Pocket Stories episodes: scene registry, title and lesson cards,
frame rendering, thumbnails. An episode's scene.py does:

    from story import *
    S = Story(background=make_background)
    @S.scene(6.0)
    def s_intro(c, t, d, T): ...
    SCENES, starts, render_frame = S.SCENES, S.starts, S.render_frame
"""
import math, os
import cairocffi as cairo
from park import W, H, FPS, rgb, fade, caption

class Story:
    def __init__(self, background):
        self.SCENES = []; self._bg = None; self._make_bg = background
    def scene(self, d):
        def deco(f):
            self.SCENES.append((f, d)); return f
        return deco
    def starts(self):
        out, acc = [], 0.0
        for _, d in self.SCENES:
            out.append(acc); acc += d
        return out, acc
    def render_frame(self, i, t):
        if self._bg is None:
            self._bg = self._make_bg()
        f, d = self.SCENES[i]
        st, _ = self.starts()
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
        c.set_source_surface(self._bg); c.paint()
        f(c, t, d, st[i] + t)
        if i == 0 and t < 0.4:
            c.set_source_rgba(0, 0, 0, 1 - t / 0.4); c.paint()
        if i == len(self.SCENES) - 1 and d - t < 0.8:
            c.set_source_rgba(0, 0, 0, 1 - (d - t) / 0.8); c.paint()
        return s

def outlined(c, txt, cx, y, size, fill='#ffffff', a=1.0, stroke='#4a2f6b'):
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size); e = c.text_extents(txt)
    if e[2] > W - 120:
        size = size * (W - 120) / e[2]; c.set_font_size(size); e = c.text_extents(txt)
    c.move_to(cx - e[2] / 2 - e[0], y); c.text_path(txt)
    c.set_source_rgba(*rgb(stroke), a); c.set_line_width(size * 0.18); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke_preserve(); c.set_source_rgba(*rgb(fill), a); c.fill()

def title_card(c, t, d, lines, sub='#4a2f6b'):
    a = fade(t, d, 0.6, 0.5)
    for k, ln in enumerate(lines):
        outlined(c, ln, W / 2, 380 + k * 140, 120, a=a)
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(52); txt = 'Pocket Stories'; e = c.text_extents(txt)
    c.move_to((W - e[2]) / 2 - e[0], 380 + len(lines) * 140 - 20); c.set_source_rgba(*rgb(sub), a); c.show_text(txt)

def lesson_card(c, t, d, lines, light=True):
    a = fade(t, d, 0.6, 0.6)
    caption(c, lines, a, y0=230, size=82)
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(54); txt = 'Pocket Stories'; e = c.text_extents(txt)
    c.move_to((W - e[2]) / 2 - e[0], 1850); c.set_source_rgba(1, 1, 1, a); c.show_text(txt)

def badge(c, x, y, txt, size):
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size); e = c.text_extents(txt)
    w, h = e[2] + size * 1.1, size * 1.55; r = h / 2
    c.new_sub_path(); c.arc(x + r, y + r, r, math.pi / 2, 3 * math.pi / 2); c.arc(x + w - r, y + r, r, -math.pi / 2, math.pi / 2); c.close_path()
    c.set_source_rgb(*rgb('#ff6f91')); c.fill()
    c.move_to(x + (w - e[2]) / 2 - e[0], y + h / 2 - e[3] / 2 - e[1]); c.set_source_rgb(1, 1, 1); c.show_text(txt)

def thumbnails(ep_dir, background, words, draw_art, wide_offset=930):
    """words: two lines, e.g. ('OOPS,', 'RAIN!'). draw_art(c) draws the characters on a 1080x1920 canvas."""
    out = os.path.join(ep_dir, 'thumbnails'); os.makedirs(out, exist_ok=True)
    bg = background()
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1920); c = cairo.Context(s)
    c.set_source_surface(bg); c.paint(); draw_art(c)
    outlined(c, words[0], 540, 360, 190); outlined(c, words[1], 540, 570, 190, fill='#ffe27a')
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(56)
    e = c.text_extents('Bedtime Story'); badge(c, 540 - (e[2] + 56 * 1.1) / 2, 620, 'Bedtime Story', 56)
    s.write_to_png(os.path.join(out, 'cover_vertical.png'))
    # wide: reuse the vertical art, cropped around the characters, text on the left
    s2 = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720); c2 = cairo.Context(s2)
    c2.save(); k = 1280 / 1080; c2.scale(k, k); c2.translate(0, -wide_offset); c2.set_source_surface(bg); c2.paint(); c2.restore()
    art = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920); ca = cairo.Context(art); draw_art(ca)
    sc = 0.75  # characters sit around y 1250-1750 on the vertical canvas
    c2.save(); c2.translate(515, 700 - 1750 * sc); c2.scale(sc, sc); c2.set_source_surface(art); c2.paint(); c2.restore()
    for k2, (w, col) in enumerate(zip(words, ('#ffffff', '#ffe27a'))):
        c2.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c2.set_font_size(140)
        e = c2.text_extents(w)
        if e[2] > 560:
            c2.set_font_size(140 * 560 / e[2]); e = c2.text_extents(w)
        x = 330 - e[2] / 2 - e[0]; y = 250 + k2 * 160
        c2.move_to(x, y); c2.text_path(w); c2.set_source_rgb(*rgb('#4a2f6b')); c2.set_line_width(26)
        c2.set_line_join(cairo.LINE_JOIN_ROUND); c2.stroke_preserve(); c2.set_source_rgb(*rgb(col)); c2.fill()
    badge(c2, 150, 430, 'Bedtime Story', 44)
    s2.write_to_png(os.path.join(out, 'thumb_16x9.png'))
