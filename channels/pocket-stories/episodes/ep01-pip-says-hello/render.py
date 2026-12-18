import subprocess, os, sys
import scene

def render_scene(i):
    f, d = scene.SCENES[i]
    nf = int(round(d * scene.FPS))
    tmp, final = f'part{i:02d}.tmp.mp4', f'part{i:02d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
                          '-s', f'{scene.W}x{scene.H}', '-r', str(scene.FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp],
                         stdin=subprocess.PIPE)
    for k in range(nf):
        s = scene.render_frame(i, k / scene.FPS)
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0:
        os.rename(tmp, final)

if __name__ == '__main__':
    for i in map(int, sys.argv[1:]):
        render_scene(i)
