import { useMemo } from "react";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { createTikTokStyleCaptions, type Caption, type TikTokPage } from "@remotion/captions";
import captionsJson from "../captions.json";
import { CAPTION_FONT } from "../fonts";
import { HIGHLIGHT_WORDS } from "../timeline";

// Big bold 1-3 word captions in the middle of the frame, popping in as each phrase is spoken.
const SWITCH_EVERY_MS = 450;
const captions = captionsJson as (Caption & { line: number })[];
const indexByStart = new Map(captions.map((c, i) => [c.startMs, i]));

const Page: React.FC<{ page: TikTokPage }> = ({ page }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, 4], [0.78, 1], {
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.back(2)),
  });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", top: 1060 }}>
      <div
        style={{
          fontFamily: CAPTION_FONT,
          fontWeight: 900,
          fontSize: 96,
          lineHeight: 1.08,
          color: "white",
          textAlign: "center",
          maxWidth: 880,
          whiteSpace: "pre-wrap",
          WebkitTextStroke: "16px black",
          paintOrder: "stroke fill",
          textShadow: "0 10px 24px rgba(0,0,0,0.55)",
          transform: `scale(${scale})`,
        }}
      >
        {page.tokens.map((t, i) => {
          const idx = indexByStart.get(t.fromMs);
          const hot = idx !== undefined && HIGHLIGHT_WORDS.has(idx);
          return (
            <span key={`${t.fromMs}-${i}`} style={{ color: hot ? "#FFD93B" : "white" }}>
              {t.text.replace(/[.,]+(?=["”]?$)/, "")}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const BigCaptions: React.FC = () => {
  const { fps } = useVideoConfig();
  const { pages } = useMemo(
    () => createTikTokStyleCaptions({ captions, combineTokensWithinMilliseconds: SWITCH_EVERY_MS }),
    [],
  );
  return (
    <AbsoluteFill>
      {pages.map((page, i) => {
        const next = pages[i + 1];
        const start = Math.round((page.startMs / 1000) * fps);
        const lastToken = page.tokens[page.tokens.length - 1];
        const naturalEnd = Math.round(((lastToken.toMs + 250) / 1000) * fps);
        const end = next ? Math.min(Math.round((next.startMs / 1000) * fps), naturalEnd) : naturalEnd;
        if (end <= start) return null;
        return (
          <Sequence key={i} from={start} durationInFrames={end - start} name={`caption ${page.text.trim()}`}>
            <Page page={page} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
