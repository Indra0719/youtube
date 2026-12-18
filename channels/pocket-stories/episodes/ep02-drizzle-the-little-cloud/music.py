import numpy as np, wave, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene

SR = 44100
DUR = scene.starts()[1]
BPM = 76
beat = 60 / BPM
n = int(SR * DUR)
out = np.zeros(n)

def hz(m):
    return 440 * 2 ** ((m - 69) / 12)

def musicbox(t0, midi, vel=0.25, length=1.6):
    i0 = int(t0 * SR); L = int(length * SR)
    if i0 >= n: return
    L = min(L, n - i0)
    t = np.arange(L) / SR
    f = hz(midi)
    env = np.exp(-t * 3.2) * np.minimum(1, t / 0.005)
    sig = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 6)
    out[i0:i0 + L] += vel * env * sig

def pad(t0, notes, length, vel=0.05):
    i0 = int(t0 * SR); L = min(int(length * SR), n - i0)
    if L <= 0: return
    t = np.arange(L) / SR
    env = np.minimum(1, t / 0.6) * np.minimum(1, (length - t) / 0.6)
    sig = sum(np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(2 * np.pi * hz(m) * 1.003 * t) for m in notes)
    out[i0:i0 + L] += vel * env * sig

# chords per bar (3 beats): C, Am, F, G
chords = [[48, 55, 64], [45, 52, 60], [41, 48, 57], [43, 50, 59]]
# melody: 8 bars of quarter notes (0 = rest)
mel = [
    [72, 76, 79], [76, 72, 0], [69, 72, 77], [74, 0, 71],
    [72, 76, 79], [81, 79, 76], [77, 74, 72], [71, 74, 72],
    [76, 79, 84], [83, 81, 79], [77, 81, 77], [74, 71, 74],
    [72, 76, 79], [76, 74, 72], [69, 72, 74], [72, 0, 0],
]
bar = 3 * beat
nbars = int(DUR / bar) + 1
for b in range(nbars):
    t0 = b * bar
    ch = chords[b % 4]
    pad(t0, ch, bar + 0.3)
    # gentle low arpeggio
    for k, m in enumerate([ch[0], ch[1], ch[2]]):
        musicbox(t0 + k * beat, m + 12, vel=0.07, length=1.2)
    if b >= 1:  # melody enters after one bar
        for k, m in enumerate(mel[(b - 1) % len(mel)]):
            if m: musicbox(t0 + k * beat, m, vel=0.2)

# simple reverb-ish echo
d = int(0.23 * SR)
wet = np.zeros_like(out)
wet[d:] += out[:-d] * 0.3
wet[2 * d:] += out[:-2 * d] * 0.15
out = out + wet
# fade in/out
fi, fo = int(0.8 * SR), int(2.5 * SR)
out[:fi] *= np.linspace(0, 1, fi)
out[-fo:] *= np.linspace(1, 0, fo)
out = out / np.max(np.abs(out)) * 0.55
pcm = (out * 32767).astype(np.int16)
stereo = np.column_stack([pcm, pcm]).ravel()
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(stereo.tobytes())
print('ok')
