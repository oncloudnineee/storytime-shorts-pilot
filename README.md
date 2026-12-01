# Storytime Shorts pilot

`pilot.mp4`: a 23-second, 1080×1920 storytime Short made entirely with free tools.

| Part | Tool | Where |
|---|---|---|
| Story | written by hand | `script.md` |
| Narration | Kokoro TTS, voice `af_heart`, runs locally | `scripts/make_voice.py` → `voice/narration.wav` |
| Caption timing | whisper.cpp (`base.en`), runs locally | `video/scripts/transcribe.mjs`, `video/scripts/align.mjs` |
| 3D set, cast, shots | Blender 5.2 (headless) + Quaternius CC0 characters | `scripts/build_scene.py`, `renders/coffee_shop.blend` |
| Edit, captions, inserts, SFX | Remotion | `video/src/` (cut list: `video/src/timeline.ts`) |
| Sound effects | synthesized, no licences | `scripts/make_sfx.py` |

Characters: Quaternius "Ultimate Modular Men/Women" packs (CC0), from poly.pizza.
They're in `downloads/characters/`. Every character shares one rig and has 24 animations
(Idle, Walk, Run, Wave, Interact, HitRecieve, ...), so any animation works on any character.

## Making the next episode

Keep the project in a **short path** (for example `C:\storytime\`). Windows can't load the voice
engine's DLLs from very long folder paths.

1. **Setup (once):** `python -m venv .venv`, then `.venv\Scripts\pip install kokoro-onnx soundfile numpy`.
   Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx GitHub releases
   (`model-files-v1.0`) into `downloads/kokoro/`. Then run `npm i` in `video/`.
2. **Voice:** edit `LINES` and `PAUSES` in `scripts/make_voice.py`, then run
   `.venv\Scripts\python -I scripts\make_voice.py <this folder> af_heart 1.1`.
   Copy `voice/narration.wav` and `voice/lines.json` into `video/public/`.
3. **Captions:** in `video/`, run `node scripts/transcribe.mjs` and then `node scripts/align.mjs`.
   Copy `public/captions.json` to `src/captions.json`.
4. **3D shots:** edit `SHOTS` in `scripts/build_scene.py` (cast, marks, animations, cameras, props).
   - Preview stills: `blender -b --factory-startup -P scripts\build_scene.py -- <this folder> preview`
   - Final frames: the same command with `final` (about 11 minutes for 660 frames on an RTX 5050 laptop).
   - Encode each shot:
     `ffmpeg -framerate 30 -i renders\A\%04d.jpg -c:v libx264 -crf 16 -pix_fmt yuv420p video\public\shots\A.mp4`
5. **Edit:** set the cut points in `video/src/timeline.ts` from the word times `align.mjs` prints.
   Preview with `npx remotion studio`, then render with `npx remotion render Pilot out/pilot.mp4`.

## Known limits of this pilot

- The characters are low-poly, more stylized than semi-realistic. Swapping in Mixamo characters
  (free Adobe account) would look closer to the reference style.
- No lip-sync, and there's no music. Add music in the YouTube Shorts editor or from the YouTube Audio Library.
- Blender logs "shadow buffer full" during the final render. A few soft shadows may be missing.
