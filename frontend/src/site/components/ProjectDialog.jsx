import { useEffect, useRef, useState } from "react";
import { asset } from "../../shared/asset";
import { Glyph } from "../../shared/Icon";
import { Bullets, Paragraphs } from "./ui";

function Part({ title, children }) {
  return <section className="mt-9 first:mt-0"><h3 className="mb-3 text-[32px]">{title}</h3>{children}</section>;
}

function Metrics({ items }) {
  const groups = Map.groupBy ? [...Map.groupBy(items, (x) => x.group)] : Object.entries(items.reduce((a, x) => ({ ...a, [x.group]: [...(a[x.group] || []), x] }), {}));
  return groups.map(([name, rows]) => (
    <div key={name} className="mb-6">
      {name && <h4 className="mb-2 text-2xl text-soft">{name}</h4>}
      <dl className="grid grid-cols-[repeat(auto-fit,minmax(150px,1fr))] gap-1.5">
        {rows.map((x, i) => (
          <div key={i} className="frame-flat flex flex-col-reverse justify-end bg-paper px-3.5 pb-2.5 pt-2">
            <dt className="text-[15px] leading-snug text-soft">{x.label}</dt>
            <dd className={`font-pixel leading-none ${x.value.length > 9 ? "text-[26px]" : "text-[40px]"}`}>{x.value}</dd>
          </div>
        ))}
      </dl>
    </div>
  ));
}

const Fact = ({ label, value }) => value ? <div><dt className="text-[15px] text-soft">{label}</dt><dd className="font-semibold leading-snug">{value}</dd></div> : null;

export default function ProjectDialog({ project, t, onClose }) {
  const ref = useRef(null);
  const [shown, setShown] = useState(project); // keeps content in place while the window closes
  useEffect(() => {
    if (project) { setShown(project); ref.current.showModal(); ref.current.querySelector("[data-scroll]")?.scrollTo(0, 0); }
    else if (ref.current.open) ref.current.close();
  }, [project]);

  const p = shown;
  const links = p ? [["github", p.github_url], ["demo", p.demo_url], ["report", p.report_url]].filter(([, url]) => url) : [];
  // A metric marked for the card with no group of its own repeats one listed below it in a group.
  const metrics = p ? (p.metrics.some((x) => x.group) ? p.metrics.filter((x) => x.group) : p.metrics) : [];

  return (
    <dialog ref={ref} aria-labelledby="project-title" onClose={onClose} onClick={(e) => e.target === ref.current && onClose()}
      className="sheet m-auto max-h-none w-[min(1040px,calc(100vw-20px))] max-w-none bg-transparent p-1.5">
      {p && (
        <article data-accent={p.accent} className="frame bg-paper">
          <div className="titlebar !py-1.5">
            <span className="min-w-0 truncate">{p.category}</span>
            <button type="button" onClick={onClose} className="btn btn-sm shrink-0"><Glyph name="close" size={12} />{t["projects.l_close"]}</button>
          </div>
          <div data-scroll tabIndex={-1} className="max-h-[calc(100dvh-96px)] overflow-y-auto overscroll-contain">
            <header className="grid border-b-[3px] border-ink bg-pale md:grid-cols-[minmax(0,1fr)_minmax(0,400px)]">
              <div className="self-center px-5 py-7 sm:px-10">
                <h2 id="project-title" className="text-5xl sm:text-6xl">{p.title}</h2>
                {p.subtitle && <p className="mt-3 text-xl leading-snug">{p.subtitle}</p>}
              </div>
              {p.cover && <img src={asset(p.cover)} alt={p.cover_alt} className="pixelated aspect-video w-full border-ink object-cover max-md:order-first max-md:border-b-[3px] md:h-full md:border-l-[3px]" />}
            </header>
            <div className="px-5 pb-10 sm:px-10">
              <div className="mt-9 grid gap-10 lg:grid-cols-[minmax(0,1fr)_260px]">
                <div className="min-w-0 max-w-[68ch]">
                  {p.overview && <Part title={t["projects.d_overview"]}><Paragraphs text={p.overview} /></Part>}
                  {p.challenge && <Part title={t["projects.d_challenge"]}><Paragraphs text={p.challenge} /></Part>}
                  {(p.approach || p.approach_points.length > 0) && <Part title={t["projects.d_approach"]}>{p.approach && <Paragraphs text={p.approach} className="last-of-type:mb-3" />}<Bullets items={p.approach_points} /></Part>}
                  {(p.implementation || p.implementation_points.length > 0) && <Part title={t["projects.d_implementation"]}>{p.implementation && <Paragraphs text={p.implementation} className="last-of-type:mb-3" />}<Bullets items={p.implementation_points} /></Part>}
                  {p.highlight && <Part title={t["projects.d_highlight"]}><div className="frame-flat bg-(--accent) px-5 py-4"><Paragraphs text={p.highlight} /></div></Part>}
                  {(metrics.length > 0 || p.results) && <Part title={t["projects.d_results"]}><Metrics items={metrics} />{p.results && <Paragraphs text={p.results} />}</Part>}
                  {p.learned.length > 0 && <Part title={t["projects.d_learned"]}><Bullets items={p.learned} /></Part>}
                  {p.next_steps && <Part title={t["projects.d_next"]}><Paragraphs text={p.next_steps} /></Part>}
                  {p.gallery.length > 0 && <div className="mt-9 grid gap-4 sm:grid-cols-2">{p.gallery.map((src) => <a key={src} href={src} target="_blank" rel="noopener noreferrer"><img src={src} alt={`Screenshot of ${p.title}`} loading="lazy" className="frame-flat w-[calc(100%-6px)]" /></a>)}</div>}
                </div>
                <aside className="space-y-7 max-lg:order-first">
                  {links.length > 0 && <div className="flex flex-col gap-3">{links.map(([k, url], i) => <a key={k} href={url} target="_blank" rel="noopener noreferrer" className="btn" style={i ? undefined : { "--face": "var(--accent)" }}>{t[`projects.l_${k}`]}<Glyph name="out" size={12} /></a>)}</div>}
                  <dl className="space-y-3">
                    <Fact label={t["projects.d_role"]} value={p.role} />
                    <Fact label={t["projects.d_type"]} value={p.category} />
                    <Fact label={t["projects.d_dataset"]} value={p.dataset} />
                  </dl>
                  {p.tech.length > 0 && <div><h3 className="mb-2.5 text-[26px]">{t["projects.d_tech"]}</h3><ul className="flex flex-wrap gap-1.5">{p.tech.map((x) => <li key={x} className="chip">{x}</li>)}</ul></div>}
                </aside>
              </div>
            </div>
          </div>
        </article>
      )}
    </dialog>
  );
}
