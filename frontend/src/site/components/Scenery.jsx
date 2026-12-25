import { useRef } from "react";
import { asset } from "../../shared/asset";
import { m, useReducedMotion, useScroll, useTransform } from "motion/react";

/** Dithered change from one sky colour to the next. */
export const Dissolve = ({ from, to }) => (
  <div aria-hidden="true" style={{ background: from }}><div className="dissolve" style={{ "--to": to }} /></div>
);

/** A piece of scenery that moves slightly slower than the page. */
export function Sprite({ src, w, h, scale = 3, depth = 40, className = "", bob }) {
  const ref = useRef(null);
  const still = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], still ? [0, 0] : [depth, -depth]);
  return (
    <m.div ref={ref} aria-hidden="true" style={{ y }} className={`pointer-events-none absolute ${className}`}>
      <img src={asset(`/art/${src}.png`)} alt="" loading="lazy" width={w * scale} height={h * scale} className={`pixelated ${bob ? "bob" : ""}`} style={{ width: w * scale, height: h * scale }} />
    </m.div>
  );
}
