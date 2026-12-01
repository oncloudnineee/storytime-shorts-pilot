import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";

export const { fontFamily: CAPTION_FONT } = loadMontserrat("normal", {
  weights: ["700", "800", "900"],
  subsets: ["latin"],
});

export const { fontFamily: UI_FONT } = loadInter("normal", {
  weights: ["400", "600", "800"],
  subsets: ["latin"],
});
