// Map whisper's word timings onto the exact script words (so captions show the real script text).
// Usage (from video/): node scripts/align.mjs   -> public/captions.json
import fs from "fs";

const whisper = JSON.parse(fs.readFileSync("public/captions_whisper.json", "utf8"));
const lines = JSON.parse(fs.readFileSync("public/lines.json", "utf8")).lines;

// 1) merge whisper tokens into words (tokens without a leading space glue onto the previous word)
const raw = [];
for (const c of whisper) {
  if (c.text.startsWith(" ") || raw.length === 0) {
    raw.push({ text: c.text.trim(), startMs: c.startMs, endMs: c.endMs });
  } else {
    const last = raw[raw.length - 1];
    if (!/[a-z0-9]/i.test(last.text) && /[a-z0-9]/i.test(c.text)) last.startMs = c.startMs; // `"` + `I`
    last.text += c.text.trim();
    if (/[a-z0-9]/i.test(c.text)) last.endMs = Math.max(last.endMs, c.endMs);
  }
}
// punctuation-only pieces: opening quotes join the next word, anything else joins the previous one
const heard = [];
for (let i = 0; i < raw.length; i++) {
  const w = raw[i];
  if (/[a-z0-9]/i.test(w.text)) heard.push(w);
  else if (w.text.includes('"') && raw[i + 1] && /^[a-z0-9]/i.test(raw[i + 1].text)) raw[i + 1].text = w.text + raw[i + 1].text;
  else if (heard.length) heard[heard.length - 1].text += w.text;
}
const norm = (w) => w.toLowerCase().replace(/[^a-z0-9]/g, "");
const heardN = heard.map((h) => norm(h.text)).filter(Boolean);
const heardT = heard.filter((h) => norm(h.text));

// 2) script words, remembering which line each belongs to
const script = [];
lines.forEach((l, li) => l.text.split(/\s+/).forEach((w) => script.push({ text: w, line: li })));
const scriptN = script.map((s) => norm(s.text));

// 3) align with edit distance (handles "hundred-dollar" vs "hundred dollar", etc.)
const n = scriptN.length, m = heardN.length;
const dp = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
for (let i = 0; i <= n; i++) dp[i][0] = i;
for (let j = 0; j <= m; j++) dp[0][j] = j;
for (let i = 1; i <= n; i++)
  for (let j = 1; j <= m; j++)
    dp[i][j] = Math.min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + (scriptN[i - 1] === heardN[j - 1] ? 0 : 1));
const match = new Array(n).fill(null);
for (let i = n, j = m; i > 0 && j > 0; ) {
  if (dp[i][j] === dp[i - 1][j - 1] + (scriptN[i - 1] === heardN[j - 1] ? 0 : 1)) { match[i - 1] = j - 1; i--; j--; }
  else if (dp[i][j] === dp[i - 1][j] + 1) i--;
  else j--;
}

// 4) timings: matched words take whisper's times; unmatched ones are spread across the gap
const out = script.map((s, i) => ({ ...s, startMs: match[i] != null ? heardT[match[i]].startMs : null, endMs: match[i] != null ? heardT[match[i]].endMs : null }));
for (let i = 0; i < n; i++) {
  if (out[i].startMs != null) continue;
  let a = i - 1; while (a >= 0 && out[a].startMs == null) a--;
  let b = i + 1; while (b < n && out[b].startMs == null) b++;
  const t0 = a >= 0 ? out[a].endMs : lines[0].start * 1000;
  const t1 = b < n ? out[b].startMs : lines[lines.length - 1].end * 1000;
  const k = b - a;
  out[i].startMs = Math.round(t0 + ((i - a - 1) / (k - 1)) * (t1 - t0));
  out[i].endMs = Math.round(t0 + ((i - a) / (k - 1)) * (t1 - t0));
}
// keep each word on until the next one starts (no flicker), and line-final words a little longer
for (let i = 0; i < n - 1; i++) {
  if (out[i + 1].line === out[i].line) out[i].endMs = Math.max(out[i].endMs, out[i + 1].startMs);
}

const captions = out.map((w, i) => ({
  text: (i === 0 ? "" : " ") + w.text,
  startMs: w.startMs,
  endMs: w.endMs,
  timestampMs: Math.round((w.startMs + w.endMs) / 2),
  confidence: match[i] != null ? 1 : 0.5,
  line: w.line,
}));
fs.writeFileSync("public/captions.json", JSON.stringify(captions, null, 2));
console.log(`aligned ${n} script words; ${match.filter((x) => x == null).length} interpolated`);
captions.forEach((c, i) => console.log(String(i).padStart(2), (c.startMs / 1000).toFixed(2), c.text));
