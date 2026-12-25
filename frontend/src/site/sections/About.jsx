import { Icon } from "../../shared/Icon";
import { asset } from "../../shared/asset";
import { Paragraphs, Reveal, SectionHead, SocialLinks, Window } from "../components/ui";
import { Sprite } from "../components/Scenery";

export default function About({ t, socials }) {
  return (
    <section id="about" className="relative overflow-x-clip bg-pale pb-20 pt-16 sm:pt-24">
      <div className="wrap relative">
        <SectionHead title={t["about.heading"]}>
          <Sprite src="cloud-1" w={74} h={31} depth={30} className="-top-6 right-0 hidden md:block" />
        </SectionHead>
        <div className="grid gap-6 lg:grid-cols-[minmax(0,1.9fr)_minmax(0,1fr)]">
          <Reveal>
            <Window title={t["about.window"]} accent="lavender">
              <div className="grid gap-7 p-5 sm:p-8 md:grid-cols-[240px_minmax(0,1fr)]">
                <div>
                  {t["about.image"] && <img src={asset(t["about.image"])} alt={t["about.image_alt"]} className="frame-flat pixelated w-[calc(100%-6px)] max-w-[360px]" />}
                  <dl className="mt-6 space-y-3.5">
                    {t["about.facts"].map((f, i) => <div key={i}><dt className="font-pixel text-xl leading-none text-violet">{f.label}</dt><dd className="mt-1 leading-snug">{f.value}</dd></div>)}
                  </dl>
                </div>
                <div>
                  <p className="mb-5 text-2xl font-semibold leading-snug">{t["about.lead"]}</p>
                  <Paragraphs text={t["about.body"]} />
                </div>
              </div>
            </Window>
          </Reveal>
          <Reveal delay={0.1} className="grid content-start gap-6 sm:max-lg:grid-cols-2">
            <Window title={t["about.education_label"]} accent="butter">
              <div className="flex gap-4 p-5">
                <Icon name="education" size={48} />
                <div><h3 className="text-[27px]">{t["education.institution"]}</h3><p className="mt-2 leading-snug">{t["education.degree"]}</p></div>
              </div>
            </Window>
            <div className="frame self-start bg-paper py-1.5"><SocialLinks socials={socials} /></div>
          </Reveal>
        </div>
      </div>
    </section>
  );
}
