import { AbsoluteFill, Sequence, staticFile, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { TIMELINE, SFX, type Clip } from "./timeline";
import { ShotView } from "./components/ShotView";
import { BillInsert } from "./components/BillInsert";
import { NextMorning } from "./components/NextMorning";
import { WebCutaway } from "./components/WebCutaway";
import { NameTagInsert } from "./components/NameTagInsert";
import { BigCaptions } from "./components/BigCaptions";
import { TopSubtitle } from "./components/TopSubtitle";

const ClipView: React.FC<{ clip: Clip }> = ({ clip }) => {
  switch (clip.kind) {
    case "shot":
      return <ShotView clip={clip} />;
    case "bill":
      return <BillInsert />;
    case "nextMorning":
      return <NextMorning />;
    case "web":
      return <WebCutaway />;
    case "nameTag":
      return <NameTagInsert />;
  }
};

export const Pilot: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      {TIMELINE.map((clip, i) => {
        const from = Math.round(clip.from * fps);
        const duration = Math.round(clip.to * fps) - from;
        return (
          <Sequence key={i} from={from} durationInFrames={duration} premountFor={fps} name={clip.kind === "shot" ? `Shot ${clip.file}` : clip.kind}>
            <ClipView clip={clip} />
          </Sequence>
        );
      })}

      <TopSubtitle />
      <BigCaptions />

      <Audio src={staticFile("narration.wav")} />
      {SFX.map(([file, t, volume], i) => (
        <Sequence key={`sfx${i}`} from={Math.round(t * fps)} durationInFrames={2 * fps} name={`sfx ${file}`}>
          <Audio src={staticFile(`sfx/${file}`)} volume={volume} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
