"""Shared build pipeline for Pocket Stories episodes.

An episode folder needs:
  scene.py   SCENES list, starts(), render_frame(i, t)  (draw with common/park.py)
  lines.py   LINES = {key: (text, scene_index, offset_seconds, voice_name, speed)}
             MUSIC = {'key': semitone shift, 'bpm': tempo, 'seed': melody variant}   (optional)
Then, from the episode folder:
  python3 ../../common/pipeline.py build        -> build/final.mp4 (narrated)
  python3 ../../common/pipeline.py build --silent
  python3 ../../common/pipeline.py lines        -> just narration, with a timing report
"""
import importlib, os, subprocess, sys, wave
import numpy as np

COMMON = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(COMMON, '..', '..', '..', 'tools', 'models')

def load(ep):
    sys.path.insert(0, ep); sys.path.insert(0, COMMON)
    scene = importlib.import_module('scene')
    lines = importlib.import_module('lines')
    return scene, lines

# ---------- music: soft music-box lullaby, varied per episode ----------
MELODIES = [
    [[72, 76, 79], [76, 72, 0], [69, 72, 77], [74, 0, 71], [72, 76, 79], [81, 79, 76], [77, 74, 72], [71, 74, 72],
     [76, 79, 84], [83, 81, 79], [77, 81, 77], [74, 71, 74], [72, 76, 79], [76, 74, 72], [69, 72, 74], [72, 0, 0]],
    [[79, 76, 72], [74, 76, 0], [77, 72, 69], [71, 74, 0], [79, 81, 79], [76, 74, 72], [72, 77, 81], [79, 0, 74],
     [76, 72, 76], [79, 84, 0], [81, 77, 74], [72, 74, 71], [76, 79, 76], [74, 72, 69], [71, 74, 71], [72, 0, 0]],
    [[67, 72, 76], [74, 72, 0], [69, 72, 76], [77, 0, 74], [67, 71, 74], [79, 77, 74], [72, 76, 79], [77, 76, 74],
     [72, 79, 76], [74, 77, 0], [72, 76, 72], [71, 0, 67], [72, 76, 79], [77, 74, 71], [72, 0, 76], [72, 0, 0]],
]
CHORDS = [[48, 55, 64], [45, 52, 60], [41, 48, 57], [43, 50, 59]]

def music(dur, key=0, bpm=76, seed=0, path='music.wav'):
    SR = 44100; n = int(SR * dur); out = np.zeros(n); beat = 60 / bpm
    hz = lambda m: 440 * 2 ** ((m + key - 69) / 12)
    def box(t0, m, vel=0.2, length=1.6):
        i0 = int(t0 * SR); L = min(int(length * SR), n - i0)
        if L <= 0: return
        t = np.arange(L) / SR; f = hz(m)
        env = np.exp(-t * 3.2) * np.minimum(1, t / 0.005)
        sig = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 4) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 6)
        out[i0:i0 + L] += vel * env * sig
    def pad(t0, notes, length, vel=0.05):
        i0 = int(t0 * SR); L = min(int(length * SR), n - i0)
        if L <= 0: return
        t = np.arange(L) / SR
        env = np.minimum(1, t / 0.6) * np.minimum(1, (length - t) / 0.6)
        out[i0:i0 + L] += vel * env * sum(np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(2 * np.pi * hz(m) * 1.003 * t) for m in notes)
    mel = MELODIES[seed % len(MELODIES)]
    bar = 3 * beat
    for b in range(int(dur / bar) + 1):
        t0 = b * bar; ch = CHORDS[b % 4]
        pad(t0, ch, bar + 0.3)
        for k, m in enumerate(ch):
            box(t0 + k * beat, m + 12, vel=0.07, length=1.2)
        if b >= 1:
            for k, m in enumerate(mel[(b - 1) % len(mel)]):
                if m: box(t0 + k * beat, m)
    d = int(0.23 * SR); wet = np.zeros_like(out)
    wet[d:] += out[:-d] * 0.3; wet[2 * d:] += out[:-2 * d] * 0.15; out += wet
    fi, fo = int(0.8 * SR), int(2.5 * SR)
    out[:fi] *= np.linspace(0, 1, fi); out[-fo:] *= np.linspace(1, 0, fo)
    out = out / np.max(np.abs(out)) * 0.55
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.column_stack([pcm, pcm]).ravel().tobytes())

# ---------- narration ----------
def narrate(scene, lines, models=None):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    models = models or os.environ.get('KOKORO_DIR', TOOLS)
    k = Kokoro(os.path.join(models, 'kokoro-v1.0.onnx'), os.path.join(models, 'voices-v1.0.bin'))
    starts, total = scene.starts(); sr = 24000
    track = np.zeros(int(total * sr) + sr); ok = True
    for key, (text, i, off, voice, speed) in lines.LINES.items():
        s, sr = k.create(text, voice=voice, speed=speed, lang='en-us')
        a = int((starts[i] + off) * sr); end = off + len(s) / sr
        span = (starts[i + 1] if i + 1 < len(starts) else total) - starts[i]
        flag = '' if end <= span - 0.2 else '  <-- runs past the scene'
        ok &= not flag
        track[a:a + len(s)] += s
        print(f'{key:>3} {voice:9} ends {end:4.1f}/{span:3.1f}s  {text}{flag}')
    track = track[:int(total * sr)]
    sf.write('narration.wav', track / np.max(np.abs(track)) * 0.9, sr)
    return ok

# ---------- video ----------
def render_scenes(ep, idxs):
    scene, _ = load(ep)
    for i in idxs:
        f, d = scene.SCENES[i]
        nf = int(round(d * scene.FPS)); tmp, final = f'part{i:02d}.tmp.mp4', f'part{i:02d}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
                              '-s', f'{scene.W}x{scene.H}', '-r', str(scene.FPS), '-i', '-', '-c:v', 'libx264',
                              '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for k in range(nf):
            p.stdin.write(bytes(scene.render_frame(i, k / scene.FPS).get_data()))
        p.stdin.close()
        if p.wait() == 0: os.rename(tmp, final)

def build(ep, silent=False):
    scene, lines = load(ep)
    out = os.path.join(ep, 'build'); os.makedirs(out, exist_ok=True); os.chdir(out)
    _, total = scene.starts()
    m = getattr(lines, 'MUSIC', {})
    music(total, m.get('key', 0), m.get('bpm', 76), m.get('seed', 0))
    n = len(scene.SCENES)
    procs = [subprocess.Popen([sys.executable, __file__, 'scenes', ep, *map(str, range(g, n, 2))]) for g in (0, 1)]
    if any(p.wait() for p in procs): sys.exit('a scene failed to render')
    with open('list.txt', 'w') as f:
        f.writelines(f"file 'part{i:02d}.mp4'\n" for i in range(n))
    ff = ['ffmpeg', '-y', '-loglevel', 'error']
    subprocess.run(ff + ['-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'video.mp4'], check=True)
    if silent:
        subprocess.run(ff + ['-i', 'video.mp4', '-i', 'music.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                             '-c:a', 'aac', '-b:a', '192k', '-shortest', 'final.mp4'], check=True)
    else:
        narrate(scene, lines)
        subprocess.run(ff + ['-i', 'video.mp4', '-i', 'music.wav', '-i', 'narration.wav', '-filter_complex',
                             '[1:a]volume=0.32[m];[2:a]aresample=44100,aformat=channel_layouts=stereo[v];'
                             '[m][v]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[a]',
                             '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                             'final.mp4'], check=True)
    print('done:', os.path.join(out, 'final.mp4'), f'{total:.1f}s')

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'scenes':
        render_scenes(os.path.abspath(sys.argv[2]), [int(x) for x in sys.argv[3:]])
    elif cmd == 'build':
        build(os.getcwd(), silent='--silent' in sys.argv)
    elif cmd == 'lines':
        scene, lines = load(os.getcwd()); os.makedirs('build', exist_ok=True); os.chdir('build'); narrate(scene, lines)
