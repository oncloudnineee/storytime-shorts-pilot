import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { Backdrop } from "./Backdrop";
import { UI_FONT } from "../fonts";

// A made-up coffee chain's "About" page, like the screenshot cutaways in storytime Shorts.
// The highlighted sentence sits in the upper half so the big captions never cover it.
export const WebCutaway: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 14 } });
  const scroll = interpolate(frame, [8, durationInFrames], [0, -50], {
    extrapolateLeft: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const highlight = interpolate(frame, [24, 40], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill>
      <Backdrop still="D" dim={0.6} />
      <div
        style={{
          position: "absolute",
          left: 70,
          top: 300,
          width: 940,
          height: 1460,
          borderRadius: 28,
          overflow: "hidden",
          background: "white",
          boxShadow: "0 40px 80px rgba(0,0,0,0.6)",
          transform: `translateY(${interpolate(enter, [0, 1], [1400, 0])}px)`,
          fontFamily: UI_FONT,
        }}
      >
        {/* browser bar */}
        <div style={{ position: "relative", zIndex: 1, background: "#ececec", padding: "20px 26px", display: "flex", alignItems: "center", gap: 14 }}>
          {["#ff5f57", "#febc2e", "#28c840"].map((c) => (
            <div key={c} style={{ width: 20, height: 20, borderRadius: 10, background: c }} />
          ))}
          <div style={{ flex: 1, marginLeft: 12, background: "white", borderRadius: 30, padding: "10px 24px", fontSize: 28, color: "#444" }}>
            copperkettlecoffee.com/about
          </div>
        </div>
        <div style={{ transform: `translateY(${scroll}px)` }}>
          {/* site header */}
          <div style={{ background: "#3b2418", color: "#f6e7d3", padding: "26px 40px", display: "flex", alignItems: "center", gap: 20 }}>
            <div style={{ width: 56, height: 56, borderRadius: 28, background: "#c8743c", border: "5px solid #f6e7d3" }} />
            <div style={{ fontSize: 42, fontWeight: 800, letterSpacing: 1 }}>Copperkettle Coffee Co.</div>
          </div>
          <div style={{ padding: "40px 56px" }}>
            <div style={{ fontSize: 28, fontWeight: 600, color: "#c8743c", letterSpacing: 3 }}>ABOUT US</div>
            <div style={{ fontSize: 72, fontWeight: 800, color: "#1d1d1d", margin: "6px 0 26px" }}>Meet our founder</div>
            <div style={{ fontSize: 44, lineHeight: 1.45, color: "#222", marginBottom: 40 }}>
              Walter Hayes opened the very first Copperkettle in 1981.{" "}
              <span
                style={{
                  fontWeight: 800,
                  backgroundImage: "linear-gradient(#ffe14d, #ffe14d)",
                  backgroundRepeat: "no-repeat",
                  backgroundSize: `${highlight}% 100%`,
                }}
              >
                Today he still owns all 340 locations
              </span>{" "}
              and visits them unannounced.
            </div>
            <Img
              src={staticFile("stills/founder.jpg")}
              style={{ width: 828, height: 640, objectFit: "cover", objectPosition: "50% 40%", borderRadius: 20 }}
            />
            <div style={{ fontSize: 32, color: "#666", marginTop: 16 }}>Walter Hayes, Founder &amp; Owner</div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
