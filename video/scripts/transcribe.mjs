// Word-level timings for the narration with whisper.cpp (runs locally, free).
// Usage (from the video/ folder): node scripts/transcribe.mjs
// Writes public/captions.json in Remotion's Caption format.
import path from "path";
import fs from "fs";
import { execSync } from "child_process";
import {
  downloadWhisperModel,
  installWhisperCpp,
  transcribe,
  toCaptions,
} from "@remotion/install-whisper-cpp";

const MODEL = "base.en";
const VERSION = "1.5.5";
const whisperDir = path.join(process.cwd(), "whisper.cpp");
const narration = path.join(process.cwd(), "public", "narration.wav");
const wav16k = path.join(process.cwd(), "whisper.cpp", "narration16k.wav");

await installWhisperCpp({ to: whisperDir, version: VERSION });
await downloadWhisperModel({ model: MODEL, folder: whisperDir });
execSync(`ffmpeg -hide_banner -loglevel error -y -i "${narration}" -ar 16000 -ac 1 "${wav16k}"`);

const whisperCppOutput = await transcribe({
  model: MODEL,
  whisperPath: whisperDir,
  whisperCppVersion: VERSION,
  inputPath: wav16k,
  tokenLevelTimestamps: true,
});
const { captions } = toCaptions({ whisperCppOutput });
fs.writeFileSync(path.join("public", "captions_whisper.json"), JSON.stringify(captions, null, 2));
console.log(captions.map((c) => `${c.startMs}-${c.endMs}:${c.text}`).join("\n"));
