import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { CAPTION_FONT } from "../fonts";

// Time-skip card: sunrise and a clock ticking to 7:02 AM (the caption says "The next morning").
export const NextMorning: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const sunY = interpolate(frame, [0, durationInFrames], [1500, 1180], { easing: Easing.out(Easing.quad) });
  const minute = Math.round(interpolate(frame, [0, 12], [0, 2], { extrapolateRight: "clamp" }));
  const pop = interpolate(frame, [0, 5], [0.8, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });
  const fadeOut = interpolate(frame, [durationInFrames - 4, durationInFrames], [1, 0], { extrapolateLeft: "clamp" });
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #0d1424 0%, #3b2a4a 55%, #f08a4b 100%)", opacity: fadeOut }}>
      <div
        style={{
          position: "absolute",
          left: 540 - 190,
          top: sunY,
          width: 380,
          height: 380,
          borderRadius: "50%",
          background: "radial-gradient(circle, #ffe7a3 0%, #ffb347 60%, rgba(255,179,71,0) 72%)",
        }}
      />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", top: -330 }}>
        <div
          style={{
            fontFamily: CAPTION_FONT,
            fontWeight: 900,
            fontSize: 190,
            color: "white",
            letterSpacing: 2,
            transform: `scale(${pop})`,
            textShadow: "0 12px 30px rgba(0,0,0,0.5)",
          }}
        >
          7:0{minute}
          <span style={{ fontSize: 90, marginLeft: 18 }}>AM</span>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
