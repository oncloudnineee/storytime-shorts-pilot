import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import type { Caption } from "@remotion/captions";
import captionsJson from "../captions.json";
import { UI_FONT } from "../fonts";

// Small full-sentence subtitle at the top: the current line, revealed word by word.
const captions = captionsJson as (Caption & { line: number })[];
const lineCount = Math.max(...captions.map((c) => c.line)) + 1;
const lines = Array.from({ length: lineCount }, (_, li) => captions.filter((c) => c.line === li));

export const TopSubtitle: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ms = (frame / fps) * 1000;

  let current = -1;
  for (let li = 0; li < lines.length; li++) {
    if (lines[li][0].startMs <= ms) current = li;
  }
  if (current < 0) return null;
  const words = lines[current];
  const lastEnd = words[words.length - 1].endMs;
  const nextStart = lines[current + 1]?.[0].startMs ?? Infinity;
  if (ms > Math.min(nextStart, lastEnd + 700)) return null;

  const shown = words.filter((w) => w.startMs <= ms).map((w) => w.text).join("");
  return (
    <AbsoluteFill style={{ top: 140, left: 70, right: 70, alignItems: "flex-start" }}>
      <div
        style={{
          fontFamily: UI_FONT,
          fontWeight: 600,
          fontSize: 38,
          lineHeight: 1.3,
          color: "white",
          background: "rgba(0,0,0,0.62)",
          padding: "8px 16px",
          borderRadius: 10,
          maxWidth: 760,
        }}
      >
        {shown.trim()}
      </div>
    </AbsoluteFill>
  );
};
