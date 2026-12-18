import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scene
from scene import pip, lumi, glow, night_background, GROUND
from story import thumbnails

def art(c):
    pip(c, 330, GROUND + 160, 1.15, blink=False, mouth='open', blush=0.5)
    glow(c, 720, 1330, 520, 0.55)
    lumi(c, 720, 1330, 2.4, 1.3, 'happy')

thumbnails(HERE, night_background, ('TOO', 'SCARED?'), art)
print('ok')
