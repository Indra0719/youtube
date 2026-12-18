import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scene
from scene import milo, bun, pip_left, hill_background, YT, GROUND
from story import thumbnails

def art(c):
    milo(c, 330, 1.45, mood='open', tilt=False, y=GROUND + 60)
    pip_left(c, 830, GROUND + 60, 0.95, blink=False, mouth='smile', blush=0.5)

thumbnails(HERE, hill_background, ('ONE MORE', 'STEP!'), art)
print('ok')
