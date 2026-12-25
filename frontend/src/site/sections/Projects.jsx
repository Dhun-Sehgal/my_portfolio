import { Glyph } from "../../shared/Icon";
import { asset } from "../../shared/asset";
import { Reveal, SectionHead } from "../components/ui";
import { Sprite } from "../components/Scenery";

const CHIPS = 5;
const SPAN = { 2: "lg:col-span-2", 3: "lg:col-span-3", 6: "lg:col-span-6" };

/** Fills every row whatever the number of projects: 5 becomes 2 + 3, 4 becomes 2 + 2. */
function span(i, n) {
  if (n === 1) return 6;
  if (n % 3 === 0) return 2;
  return i < (n % 3 === 2 ? 2 : 4) ? 3 : 2;
}

function Card({ p, t, onOpen, wide }) {
  const key = p.metrics.filter((x) => x.card).slice(0, 3);
  return (
    <article data-project data-accent={p.accent}
      className="frame group relative flex h-[calc(100%-6px)] flex-col bg-paper transition-transform duration-150 ease-[steps(3)] hover:-translate-y-1.5">
      <div className="titlebar"><span>{p.category}</span>{p.featured && <span className="flex shrink-0 items-center gap-1.5"><Glyph name="star" />{t["projects.featured"]}</span>}</div>
      <div className={`flex flex-1 flex-col ${wide ? "lg:grid lg:grid-cols-2" : ""}`}>
        {p.cover && (
          <div className={`overflow-hidden border-ink max-lg:border-b-[3px] ${wide ? "lg:border-r-[3px]" : "border-b-[3px]"}`}>
            <img src={asset(p.cover)} alt={p.cover_alt} loading="lazy" className={`pixelated aspect-video w-full object-cover ${wide ? "lg:aspect-auto lg:h-full" : ""}`} />
          </div>
        )}
        <div className={`flex flex-1 flex-col p-5 sm:p-6 ${wide ? "lg:p-10" : ""}`}>
          <h3 className={wide ? "text-5xl" : "text-[34px]"}>{p.title}</h3>
          <p className={`mt-3 ${wide ? "text-lg" : "text-[16px]"}`}>{p.summary}</p>
          {key.length > 0 && (
            <dl className="mt-4 flex flex-wrap gap-x-6 gap-y-2">
              {key.map((x, i) => <div key={i} className="flex flex-col-reverse"><dt className="text-sm text-soft">{x.label}</dt><dd className="font-pixel text-[32px] leading-none">{x.value}</dd></div>)}
            </dl>
          )}
          <div className="mt-auto pt-5">
            <ul aria-label={t["projects.d_tech"]} className="flex flex-wrap gap-1.5">
              {(wide ? p.tech : p.tech.slice(0, CHIPS)).map((x) => <li key={x} className="chip">{x}</li>)}
              {!wide && p.tech.length > CHIPS && <li className="chip !bg-transparent text-soft">+{p.tech.length - CHIPS} more</li>}
            </ul>
            {/* after:inset-0 makes the whole card a click target while keeping one real button */}
            <button type="button" data-stretch onClick={() => onOpen(p)} aria-label={`${t["projects.open"]}: ${p.title}`} aria-haspopup="dialog" className="btn mt-5 after:absolute after:inset-0" style={{ "--face": "var(--accent)" }}>{t["projects.open"]}</button>
          </div>
        </div>
      </div>
    </article>
  );
}

export default function Projects({ t, projects, onOpen }) {
  const featured = projects.filter((p) => p.featured), rest = projects.filter((p) => !p.featured);
  return (
    <section id="projects" className="relative overflow-x-clip bg-day pb-20 pt-10 sm:pt-16">
      <Sprite src="cloud-2" w={56} h={23} depth={60} className="left-[2%] top-[38%] hidden 2xl:block" />
      <div className="wrap relative">
        <SectionHead title={t["projects.heading"]} intro={t["projects.intro"]}>
          <Sprite src="island-a" w={84} h={64} depth={34} bob className="-top-14 right-0 hidden lg:block" />
        </SectionHead>
        <div className="grid gap-x-5 gap-y-8 sm:grid-cols-2 lg:grid-cols-6">
          {featured.map((p) => <Reveal key={p.id} className="sm:col-span-2 lg:col-span-6"><Card wide {...{ p, t, onOpen }} /></Reveal>)}
          {rest.map((p, i) => <Reveal key={p.id} className={`min-w-0 ${SPAN[span(i, rest.length)]}`}><Card {...{ p, t, onOpen }} /></Reveal>)}
        </div>
      </div>
    </section>
  );
}
