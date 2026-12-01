"""Generate the narration with Kokoro (local, free) and record where each line starts/ends.

Usage: python -I make_voice.py <pilot dir> [voice] [speed]
Writes voice/narration.wav and voice/lines.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

pilot = Path(sys.argv[1])
voice = sys.argv[2] if len(sys.argv) > 2 else "af_heart"
speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.1

LINES = [
    "I was working the register when an old man tried to pay for one coffee with a hundred-dollar bill.",
    "My manager snatched it, held it up to the light, and said, \"We don't take fake money here.\"",
    "He just smiled and walked out.",
    "The next morning, he came back. In a suit.",
    "Turns out, he owns the whole chain.",
    "He looked at my manager and said, \"Still think it's fake?\"",
    "Then he handed me her name tag.",
    "I'm the manager now.",
]
# Pause after each line (seconds) - a beat before the twist and the payoff.
PAUSES = [0.25, 0.3, 0.45, 0.3, 0.3, 0.45, 0.35, 0.6]
LEAD_IN = 0.15


def trim(x, sr, thresh=0.01):
    """Trim leading/trailing near-silence so our pauses are the only gaps."""
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return x
    pad = int(0.03 * sr)
    return x[max(0, idx[0] - pad): min(len(x), idx[-1] + pad)]


kokoro = Kokoro(str(pilot / "downloads/kokoro/kokoro-v1.0.onnx"), str(pilot / "downloads/kokoro/voices-v1.0.bin"))
chunks, meta, t = [], [], 0.0
sr_out = None
for i, (line, pause) in enumerate(zip(LINES, PAUSES)):
    samples, sr = kokoro.create(line, voice=voice, speed=speed, lang="en-us")
    sr_out = sr
    if i == 0:
        chunks.append(np.zeros(int(LEAD_IN * sr), dtype=np.float32))
        t += LEAD_IN
    s = trim(samples.astype(np.float32), sr)
    dur = len(s) / sr
    meta.append({"index": i, "text": line, "start": round(t, 3), "end": round(t + dur, 3)})
    chunks.append(s)
    chunks.append(np.zeros(int(pause * sr), dtype=np.float32))
    t += dur + pause

audio = np.concatenate(chunks)
audio = audio / max(1e-6, np.abs(audio).max()) * 0.89  # normalize to about -1 dBFS
out = pilot / "voice"
out.mkdir(exist_ok=True)
sf.write(out / "narration.wav", audio, sr_out)
json.dump({"voice": voice, "speed": speed, "sampleRate": sr_out, "duration": round(len(audio) / sr_out, 3), "lines": meta},
          open(out / "lines.json", "w"), indent=2)
print(f"wrote {out/'narration.wav'}  duration={len(audio)/sr_out:.2f}s")
for m in meta:
    print(f"  {m['start']:6.2f}-{m['end']:6.2f}  {m['text']}")
