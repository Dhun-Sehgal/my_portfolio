import { Icon } from "../../shared/Icon";
import { Reveal, SectionHead } from "../components/ui";

export default function Toolbox({ t, categories }) {
  return (
    <section id="toolbox" className="on-dark relative bg-dusk pb-16 pt-6 sm:pt-12">
      <div className="wrap">
        <SectionHead dark title={t["toolbox.heading"]} intro={t["toolbox.intro"]} />
        <Reveal>
          <div className="frame bg-deep [--cast:rgb(29_18_56/0.4)]">
            {categories.filter((c) => c.skills.length).map((c) => (
              <div key={c.id} data-accent={c.accent} className="grid gap-x-6 gap-y-3 border-ink p-4 not-first:border-t-[3px] sm:p-6 lg:grid-cols-[210px_minmax(0,1fr)]">
                <h3 className="flex items-center gap-3 self-start text-[27px] text-(--accent) lg:pt-4"><i aria-hidden="true" className="size-3 shrink-0 bg-(--accent)" />{c.name}</h3>
                <ul className="grid grid-cols-2 gap-1.5 sm:grid-cols-3 xl:grid-cols-5">
                  {c.skills.map((s) => (
                    <li key={s.id} className="group frame-flat flex min-h-[64px] items-center gap-2.5 bg-indigo px-2.5 py-2 text-paper [--line:var(--color-ink)] hover:[--line:var(--accent)]">
                      <Icon name={s.icon} size={32} className="max-sm:!size-6 transition-transform duration-150 ease-[steps(3)] group-hover:-translate-y-1" />
                      <span className="min-w-0 text-[14px] font-semibold sm:text-[15px] leading-tight [overflow-wrap:break-word]">{s.name.replace("/", "/\u200b")}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </Reveal>
      </div>
    </section>
  );
}
