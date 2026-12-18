import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scene
from scene import pip, bun, carrot, heart, GROUND
from story import thumbnails
from park import make_background

def art(c):
    pip(c, 300, GROUND + 160, 1.15, blink=False, mouth='smile', blush=0.6)
    bun(c, 790, GROUND + 160, 1.15, blink=False, mouth='open')
    carrot(c, 470, GROUND + 20, 1.6, 1.2, half='bottom')
    carrot(c, 610, GROUND + 20, 1.6, 1.9, half='top')
    heart(c, 540, 1060, 1.3, 0.95)

thumbnails(HERE, make_background, ('HALF', 'FOR YOU!'), art)
print('ok')
