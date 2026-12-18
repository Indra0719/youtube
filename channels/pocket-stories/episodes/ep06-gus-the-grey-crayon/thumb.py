import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scene
from scene import crayon, desk_background, heart
from story import thumbnails

def art(c):
    crayon(c, 300, 1720, 'grey', 1.25, 'sad')
    crayon(c, 620, 1720, 'pink', 1.15, 'open')
    crayon(c, 840, 1720, 'blue', 1.15, 'happy')
    heart(c, 470, 1150, 1.1, 0.95)

thumbnails(HERE, desk_background, ('NOBODY', 'NEEDS ME?'), art)
print('ok')
