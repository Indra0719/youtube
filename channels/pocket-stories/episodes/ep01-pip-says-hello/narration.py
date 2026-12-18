"""Narration for episode 1, read by the Kokoro 'af_heart' voice.

Writes one WAV per line into the current folder plus narration.wav, a single
track with every line placed at its scene's start time plus an offset.
Needs the Kokoro model files; run tools/setup_tts.sh once to download them.
"""
import os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene

MODELS = os.environ.get('KOKORO_DIR', os.path.join(HERE, '..', '..', '..', '..', 'tools', 'models'))
VOICE, SPEED = 'af_heart', 0.82

# key: (text, scene index, seconds after the scene starts)
LINES = {
    '0':  ("Pip Learns to Say Hello.", 0, 0.9),
    '1':  ("This is Pip. Pip is a little hedgehog.", 1, 0.5),
    '2':  ("And Pip was very... very shy.", 2, 0.5),
    '3':  ("One day at the park, Pip saw a bunny named Bun.", 3, 0.5),
    '4a': ("Pip wanted to say hello...", 4, 0.35),
    '4b': ("but he got so nervous, he curled into a ball!", 4, 2.7),
    '5':  ("Pip took a big breath. In... and out.", 5, 1.4),
    '6':  ("Hhh... hello, said Pip, in a tiny voice.", 6, 0.6),
    '7':  ("Hello! said Bun. Want to play?", 7, 0.45),
    '8':  ("And they played all afternoon!", 8, 0.5),
    '9':  ("Saying hello is a little bit brave. And that's enough.", 9, 0.8),
}

def main():
    k = Kokoro(os.path.join(MODELS, 'kokoro-v1.0.onnx'), os.path.join(MODELS, 'voices-v1.0.bin'))
    starts, total = scene.starts()
    sr = 24000
    track = np.zeros(int(total * sr) + sr)
    for key, (text, i, off) in LINES.items():
        s, sr = k.create(text, voice=VOICE, speed=SPEED, lang='en-us')
        sf.write(f'n{key}.wav', s, sr)
        a = int((starts[i] + off) * sr)
        track[a:a + len(s)] += s
        print(f'{key:>3} {len(s) / sr:5.2f}s  {text}')
    track = track[:int(total * sr)]
    track = track / np.max(np.abs(track)) * 0.9
    sf.write('narration.wav', track, sr)

if __name__ == '__main__':
    main()
