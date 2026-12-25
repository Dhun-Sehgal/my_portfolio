import { m } from "motion/react";
import { Icon } from "../../shared/Icon";
import { Bullets, Reveal, SectionHead, Window } from "../components/ui";
import { Sprite } from "../components/Scenery";

const CELLS = 50; // each cell is 2%

function Bar({ label, value, color, strong }) {
  const fmt = `${+value.toFixed(1)}%`;
  return (
    <div className="mt-6">
      <div className="flex items-end justify-between gap-4">
        <span className={`font-pixel text-[28px] leading-none ${strong ? "text-paper" : "text-lav"}`}>{label}</span>
        <span className={`font-pixel leading-[0.8] ${strong ? "text-[84px]" : "text-[52px] text-lav"}`} style={strong ? { color } : undefined}>{fmt}</span>
      </div>
      <div role="img" aria-label={`${label}: ${fmt}`} className="mt-3 grid grid-cols-[repeat(50,minmax(0,1fr))] gap-px sm:gap-[2px]">
        {Array.from({ length: CELLS }, (_, i) => (
          <span key={i} className="relative h-8 bg-indigo">
            {(i + 0.5) * (100 / CELLS) <= value && (
              <m.i className="absolute inset-0" style={{ background: strong ? color : "var(--color-lav)" }} initial={{ opacity: 0 }} whileInView={{ opacity: 1 }}
                viewport={{ once: true }} transition={{ delay: 0.2 + i * 0.022, duration: 0.01 }} />
            )}
          </span>
        ))}
      </div>
    </div>
  );
}

function Entry({ x }) {
  const compare = x.compare_a != null && x.compare_b != null;
  const board = compare || x.metrics.length > 0;
  return (
    <Window title={x.dates} accent="peach" as="article">
      <div className={`grid ${board ? "lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]" : ""}`}>
        <div className="p-5 sm:p-9">
          <div className="flex items-start gap-5">
            <Icon name="trophy" size={64} />
            <div><h3 className="text-[40px]">{x.role}</h3><p className="mt-1 font-pixel text-[28px] leading-none text-violet">{x.organisation}</p></div>
          </div>
          {x.summary && <p className="mt-6 text-lg font-medium leading-relaxed">{x.summary}</p>}
          <Bullets items={x.points} className="mt-6" />
        </div>
        {board && (
          <div className="bg-deep p-5 text-paper sm:p-9 max-lg:border-t-[3px] lg:border-l-[3px] border-ink">
            {compare && <><h4 className="text-[34px]">{x.compare_title}</h4><Bar strong color="var(--color-butter)" label={x.compare_a_label} value={x.compare_a} /><Bar label={x.compare_b_label} value={x.compare_b} /></>}
            {x.metrics.length > 0 && (
              <dl className={`grid grid-cols-2 gap-5 ${compare ? "mt-9 border-t-[3px] border-indigo pt-6" : ""}`}>
                {x.metrics.map((k, i) => <div key={i} className="flex flex-col-reverse justify-end"><dt className="text-[15px] leading-snug text-pale">{k.label}</dt><dd className="font-pixel text-[46px] leading-none text-cyan">{k.value}</dd></div>)}
              </dl>
            )}
          </div>
        )}
      </div>
    </Window>
  );
}

export default function Experience({ t, items }) {
  return (
    <section id="experience" className="relative overflow-x-clip bg-gold pb-20 pt-10 sm:pt-16">
      <div className="wrap relative">
        <SectionHead title={t["experience.heading"]} intro={t["experience.intro"]}>
          <Sprite src="cloud-3" w={72} h={28} depth={30} className="-top-2 right-4 hidden md:block" />
        </SectionHead>
        <div className="space-y-8">{items.map((x) => <Reveal key={x.id}><Entry x={x} /></Reveal>)}</div>
      </div>
    </section>
  );
}
