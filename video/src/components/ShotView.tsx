import { AbsoluteFill, interpolate, random, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { Video } from "@remotion/media";
import type { ShotClip } from "../timeline";

// One rendered Blender shot, with a slow push-in, an optional zoom punch and an optional shake.
export const ShotView: React.FC<{ clip: ShotClip }> = ({ clip }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const drift = interpolate(frame, [0, durationInFrames], [1, 1.04]);
  let punch = 0;
  if (clip.punchAt !== undefined) {
    const p = (clip.punchAt - clip.from) * fps;
    punch = interpolate(frame, [p, p + 4], [0, 0.2], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
  }
  let dx = 0;
  let dy = 0;
  if (clip.shake) {
    const decay = interpolate(frame, [0, 10], [1, 0], { extrapolateRight: "clamp" });
    dx = (random(`x${frame}`) - 0.5) * 40 * decay;
    dy = (random(`y${frame}`) - 0.5) * 40 * decay;
  }

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `translate(${dx}px, ${dy}px) scale(${drift + punch})`,
          transformOrigin: "50% 38%",
        }}
      >
        <Video
          src={staticFile(`shots/${clip.file}.mp4`)}
          trimBefore={clip.trimBeforeFrames}
          playbackRate={clip.playbackRate ?? 1}
          muted
          objectFit="cover"
          style={{ width: "100%", height: "100%" }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
