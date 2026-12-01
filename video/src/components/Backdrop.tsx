import { AbsoluteFill, Img, staticFile } from "remotion";

// A blurred, darkened still from a 3D shot, used behind the 2D inserts.
export const Backdrop: React.FC<{ still: string; dim?: number }> = ({ still, dim = 0.55 }) => (
  <AbsoluteFill>
    <Img
      src={staticFile(`stills/${still}.jpg`)}
      style={{ width: "100%", height: "100%", objectFit: "cover", filter: "blur(18px)", transform: "scale(1.1)" }}
    />
    <AbsoluteFill style={{ background: `rgba(0,0,0,${dim})` }} />
  </AbsoluteFill>
);
