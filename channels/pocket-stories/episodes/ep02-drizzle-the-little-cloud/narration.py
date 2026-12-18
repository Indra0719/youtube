"""Narration for episode 2. Narrator: Kokoro 'af_heart'. The flowers: 'af_sky', a little faster.

Writes one WAV per line plus narration.wav, each line placed at its scene's
start time plus an offset. Run tools/setup_tts.sh once to download the model.
"""
import os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene

MODELS = os.environ.get('KOKORO_DIR', os.path.join(HERE, '..', '..', '..', '..', 'tools', 'models'))
NARRATOR = ('af_heart', 0.82)
FLOWERS = ('af_sky', 0.95)

# key: (text, scene index, seconds after the scene starts, voice)
LINES = {
    '0':  ("Drizzle the Little Cloud.", 0, 0.9, NARRATOR),
    '1':  ("High up in the sky, lived a little cloud named Drizzle.", 1, 0.5, NARRATOR),
    '2':  ("Drizzle loved to rain. Pitter, patter, pitter!", 2, 0.5, NARRATOR),
    '3':  ("One sunny day, Pip and Bun were having a picnic.", 3, 0.5, NARRATOR),
    '4':  ("Oops! Drizzle rained right on their sandwiches!", 4, 0.9, NARRATOR),
    '5':  ("Drizzle felt so sad. A little tear rolled down.", 5, 0.5, NARRATOR),
    '6a': ("Then Drizzle heard tiny voices from the garden.", 6, 0.4, NARRATOR),
    '6b': ("We're so thirsty!", 6, 3.75, FLOWERS),
    '7':  ("So Drizzle rained gently... gently, on the flowers.", 7, 0.6, NARRATOR),
    '8':  ("The flowers stood up tall... and out came a rainbow!", 8, 0.6, NARRATOR),
    '9':  ("Everyone has something special to give. It just needs the right time.", 9, 0.8, NARRATOR),
}

def main():
    k = Kokoro(os.path.join(MODELS, 'kokoro-v1.0.onnx'), os.path.join(MODELS, 'voices-v1.0.bin'))
    starts, total = scene.starts()
    sr = 24000
    track = np.zeros(int(total * sr) + sr)
    for key, (text, i, off, (voice, speed)) in LINES.items():
        s, sr = k.create(text, voice=voice, speed=speed, lang='en-us')
        sf.write(f'n{key}.wav', s, sr)
        a = int((starts[i] + off) * sr)
        end = starts[i] + off + len(s) / sr
        nxt = starts[i + 1] if i + 1 < len(starts) else total
        flag = '' if end <= nxt - 0.2 else '  <-- runs into the next scene'
        track[a:a + len(s)] += s
        print(f'{key:>3} {len(s) / sr:5.2f}s ends {end - starts[i]:4.1f}/{nxt - starts[i]:3.1f}  {text}{flag}')
    track = track[:int(total * sr)]
    track = track / np.max(np.abs(track)) * 0.9
    sf.write('narration.wav', track, sr)

if __name__ == '__main__':
    main()
