import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Backdrop } from "./Backdrop";
import { CAPTION_FONT } from "../fonts";

// The manager's name tag, now hers.
export const NameTagInsert: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 10, mass: 0.5 } });
  const shine = interpolate(frame, [6, 20], [-60, 160], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      <Backdrop still="G" />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", top: -140 }}>
        <div
          style={{
            position: "relative",
            width: 760,
            height: 290,
            borderRadius: 26,
            overflow: "hidden",
            background: "linear-gradient(135deg, #f6d77a 0%, #c99a2e 45%, #f3d27a 70%, #b8861f 100%)",
            border: "6px solid #8a6416",
            boxShadow: "0 30px 60px rgba(0,0,0,0.6)",
            transform: `rotate(${interpolate(enter, [0, 1], [18, -4])}deg) scale(${interpolate(enter, [0, 1], [0.2, 1])})`,
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            alignItems: "center",
            fontFamily: CAPTION_FONT,
          }}
        >
          <div style={{ fontSize: 44, fontWeight: 800, color: "#3a2a06", letterSpacing: 10 }}>COPPERKETTLE</div>
          <div style={{ fontSize: 120, fontWeight: 900, color: "#1c1404", lineHeight: 1 }}>MANAGER</div>
          <div
            style={{
              position: "absolute",
              top: 0,
              bottom: 0,
              left: `${shine}%`,
              width: 120,
              background: "linear-gradient(90deg, transparent, rgba(255,255,255,0.75), transparent)",
              transform: "skewX(-20deg)",
            }}
          />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
