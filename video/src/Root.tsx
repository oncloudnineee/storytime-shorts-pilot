import { Composition } from "remotion";
import { Pilot } from "./Pilot";
import { DURATION_S, FPS } from "./timeline";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Pilot"
      component={Pilot}
      durationInFrames={Math.round(DURATION_S * FPS)}
      fps={FPS}
      width={1080}
      height={1920}
    />
  );
};
