import { Icon } from "../../shared/Icon";
import { asset } from "../../shared/asset";
import { Reveal, SectionHead } from "../components/ui";
import { Sprite } from "../components/Scenery";

export default function Exploring({ t, goals }) {
  if (!goals.length) return null;
  return (
    <section id="exploring" className="on-dark night pixelated relative overflow-x-clip pb-16 pt-6 sm:pt-12" style={{ background: `url(${asset("/art/stars.png")}) center top / 1440px 780px var(--color-deep)` }}>
      <div className="wrap relative">
        <SectionHead dark title={t["exploring.heading"]} intro={t["exploring.intro"]}>
          <Sprite src="planet" w={92} h={64} scale={2} depth={26} className="-top-4 right-2 hidden md:block" />
        </SectionHead>
        <Reveal>
          <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-[repeat(auto-fit,minmax(200px,1fr))]">
            {goals.map((g) => (
              <li key={g.id} className="frame flex gap-4 bg-paper p-4 lg:flex-col">
                <Icon name={g.icon} size={48} />
                <div className="flex flex-1 flex-col">
                  <h3 className="text-[27px]">{g.title}</h3>
                  {g.note && <p className="mt-1 text-[15px] leading-snug">{g.note}</p>}
                  <p className="mt-auto flex items-center gap-2 pt-2 text-[15px] text-soft"><i aria-hidden="true" className="twinkle size-2.5 bg-mint shadow-[0_0_0_2px_var(--color-ink)]" />{t["exploring.status"]}</p>
                </div>
              </li>
            ))}
          </ul>
        </Reveal>
      </div>
    </section>
  );
}
