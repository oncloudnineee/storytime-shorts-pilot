import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Backdrop } from "./Backdrop";
import { CAPTION_FONT } from "../fonts";

// Close-up of a (stylised, made-up) hundred-dollar bill.
const Bill: React.FC = () => (
  <svg width={880} height={400} viewBox="0 0 880 400">
    <rect x={6} y={6} width={868} height={388} rx={20} fill="#c8d6b5" stroke="#56704c" strokeWidth={10} />
    <rect x={36} y={34} width={808} height={332} rx={10} fill="none" stroke="#7d9670" strokeWidth={4} strokeDasharray="10 8" />
    <ellipse cx={440} cy={200} rx={120} ry={140} fill="#e4ecd8" stroke="#56704c" strokeWidth={6} />
    <circle cx={440} cy={165} r={48} fill="#6e8a62" />
    <path d="M350 300 Q440 215 530 300 Z" fill="#6e8a62" />
    <circle cx={190} cy={200} r={62} fill="none" stroke="#56704c" strokeWidth={6} />
    <circle cx={690} cy={200} r={62} fill="none" stroke="#56704c" strokeWidth={6} />
    {[
      [100, 105],
      [780, 105],
      [100, 345],
      [780, 345],
    ].map(([x, y], i) => (
      <text key={i} x={x} y={y} textAnchor="middle" fontFamily={CAPTION_FONT} fontWeight={900} fontSize={56} fill="#2f4a2b">
        100
      </text>
    ))}
    <text x={440} y={385 - 12} textAnchor="middle" fontFamily={CAPTION_FONT} fontWeight={800} fontSize={30} fill="#2f4a2b" letterSpacing={6}>
      ONE HUNDRED
    </text>
  </svg>
);

export const BillInsert: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 12, mass: 0.6 } });
  const rot = interpolate(enter, [0, 1], [-25, -6]);
  const float = Math.sin(frame / 7) * 6;
  const rays = frame * 1.2;
  return (
    <AbsoluteFill>
      <Backdrop still="A" />
      <AbsoluteFill
        style={{
          background: `repeating-conic-gradient(from ${rays}deg at 50% 46%, rgba(255,240,180,0.10) 0deg 10deg, transparent 10deg 24deg)`,
        }}
      />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", top: -120 }}>
        <div
          style={{
            transform: `translateY(${float}px) rotate(${rot}deg) scale(${interpolate(enter, [0, 1], [0.3, 1.08])})`,
            filter: "drop-shadow(0 30px 40px rgba(0,0,0,0.6))",
          }}
        >
          <Bill />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
