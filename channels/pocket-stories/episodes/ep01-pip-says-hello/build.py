"""Build episode 1 end to end into build/.

    python3 build.py            # video + music + narration -> build/final.mp4
    python3 build.py --silent   # skip narration (no voice model needed)

Steps: music.py -> render.py (one file per scene, two at a time) -> concat
-> narration.py -> mix (music at 32%, loudness-normalised to -16 LUFS).
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'build')
os.makedirs(OUT, exist_ok=True)
os.chdir(OUT)
sys.path.insert(0, HERE)
import scene

def run(*cmd):
    subprocess.run(cmd, check=True)

def main(silent=False):
    py = sys.executable
    run(py, os.path.join(HERE, 'music.py'))
    n = len(scene.SCENES)
    evens = [str(i) for i in range(0, n, 2)]
    odds = [str(i) for i in range(1, n, 2)]
    procs = [subprocess.Popen([py, os.path.join(HERE, 'render.py'), *g]) for g in (evens, odds)]
    if any(p.wait() for p in procs):
        sys.exit('a scene failed to render')
    with open('list.txt', 'w') as f:
        for i in range(n):
            f.write(f"file 'part{i:02d}.mp4'\n")
    run('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'video.mp4')
    if silent:
        run('ffmpeg', '-y', '-loglevel', 'error', '-i', 'video.mp4', '-i', 'music.wav', '-map', '0:v', '-map', '1:a',
            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'final.mp4')
    else:
        run(py, os.path.join(HERE, 'narration.py'))
        run('ffmpeg', '-y', '-loglevel', 'error', '-i', 'video.mp4', '-i', 'music.wav', '-i', 'narration.wav',
            '-filter_complex',
            '[1:a]volume=0.32[m];[2:a]aresample=44100,aformat=channel_layouts=stereo[v];'
            '[m][v]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[a]',
            '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'final.mp4')
    print('done:', os.path.join(OUT, 'final.mp4'))

if __name__ == '__main__':
    main(silent='--silent' in sys.argv)
