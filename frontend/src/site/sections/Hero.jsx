import { useRef } from "react";
import { asset } from "../../shared/asset";
import { m, useReducedMotion, useScroll, useTransform } from "motion/react";
import { Glyph } from "../../shared/Icon";

import ResumeButton from "../components/ResumeButton";

const STARS = [[8, 16], [23, 34], [41, 13], [57, 25], [66, 11], [91, 42], [48, 41]];

function Layer({ src, h, y, bottom }) {
  return <m.div aria-hidden="true" className="pixelated absolute inset-x-0" style={{ y, bottom, height: h * 3, background: `url(${asset(`/art/${src}.png`)}) center bottom / 1440px ${h * 3}px repeat-x` }} />;
}

export default function Hero({ t }) {
  const ref = useRef(null);
  const still = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end start"] });
  const shift = (px) => useTransform(scrollYProgress, [0, 1], [0, still ? 0 : px]);
  const far = shift(170), mid = shift(110), near = shift(40);

  return (
    <section id="home" ref={ref} className="on-dark relative flex min-h-svh flex-col overflow-hidden text-paper lg:min-h-[max(100svh,760px)]"
      style={{ background: `url(${asset("/art/sky-dawn.png")}) center bottom / 1440px 1020px repeat-x var(--color-ink)`, imageRendering: "pixelated" }}>
      {STARS.map(([x, y], i) => <i key={i} aria-hidden="true" className="twinkle absolute max-lg:hidden size-[3px] bg-paper shadow-[3px_0_#b79cff,-3px_0_#b79cff,0_3px_#b79cff,0_-3px_#b79cff]" style={{ left: `${x}%`, top: `${y}%`, animationDelay: `${i * -0.7}s` }} />)}
      <m.img src={asset("/art/planet.png")} alt="" style={{ y: far }} width="276" height="192" className="pixelated absolute right-[-60px] top-[72px] w-[184px] sm:right-[4%] sm:max-lg:top-[230px] lg:w-[276px]" />
      <m.div aria-hidden="true" style={{ y: mid }} className="absolute left-[44%] top-[15%] hidden xl:block"><img src={asset("/art/island-b.png")} alt="" width="112" height="88" className="pixelated bob" style={{ animationDelay: "-2s" }} /></m.div>
      <Layer src="clouds-back" h={90} y={mid} bottom={60} />

      <div className="wrap relative grid flex-1 content-start gap-x-6 pb-[150px] pt-[104px] lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:content-center lg:pb-[190px] lg:pt-[90px]">
        <div className="relative z-10 lg:self-center">
          <h1 className="text-[clamp(84px,24vw,128px)] uppercase leading-[0.74] tracking-[-0.01em] [text-shadow:0_6px_0_#6d45d9] xl:text-[168px]">{t["profile.name"]}</h1>
          <p className="mt-7 font-pixel text-[26px] leading-tight text-butter sm:text-[32px]">{t["profile.identity"]}</p>
          <p className="mt-6 text-2xl font-semibold">{t["hero.greeting"]}</p>
          <p className="mt-1 max-w-[38ch] text-xl leading-normal">{t["hero.intro"]}</p>
          <div className="mt-8 flex flex-wrap gap-4">
            <a href="#projects" className="btn" style={{ "--face": "var(--color-butter)" }}>{t["hero.primary"]}<Glyph name="down" size={14} /></a>
            <a href="#contact" className="btn">{t["hero.secondary"]}</a>
            <ResumeButton t={t} />
          </div>
        </div>
        <m.div style={{ y: near }} className="relative mt-10 flex justify-center lg:mt-0 lg:self-center">
          <div className="bob"><div role="img" aria-label={t["hero.art_alt"]} className="island [--s:1.4] sm:[--s:2] xl:[--s:2.6] 2xl:[--s:3]" /></div>
        </m.div>
      </div>
      <Layer src="clouds-front" h={90} bottom={-3} />
    </section>
  );
}
