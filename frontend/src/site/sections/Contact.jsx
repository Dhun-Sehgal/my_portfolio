import { Icon } from "../../shared/Icon";
import { asset } from "../../shared/asset";
import { Reveal, SectionHead, SocialLinks } from "../components/ui";
import ResumeButton from "../components/ResumeButton";

const strip = (src) => ({ background: `url(${asset(`/art/${src}.png`)}) center bottom / 1280px 300px repeat-x`, height: 300 });

export default function Contact({ t, socials }) {
  const mail = `mailto:${t["contact.email"]}${t["contact.subject"] ? `?subject=${encodeURIComponent(t["contact.subject"])}` : ""}`;
  return (
    <section id="contact" className="on-dark night pixelated relative overflow-hidden" style={{ background: `url(${asset("/art/stars.png")}) 30% top / 1440px 780px var(--color-ink)` }}>
      <div className="wrap relative z-10 pb-[330px] pt-10 sm:pt-16">
        <div className="grid items-start gap-10 lg:grid-cols-[minmax(0,1.5fr)_minmax(0,1fr)]">
          <div>
            <SectionHead dark title={t["contact.heading"]} intro={t["contact.intro"]} />
            <div className="flex flex-wrap gap-4"><a href={mail} className="btn !min-h-[56px] !px-7 !text-[29px]" style={{ "--face": "var(--color-butter)" }}><Icon name="mail" size={32} />{t["contact.button"]}</a>
            <ResumeButton t={t} className="!min-h-[56px] !px-7 !text-[29px]" /></div>
            <p className="mt-5 text-pale">{t["contact.email"]}</p>
          </div>
          <Reveal><div className="frame bg-paper py-1.5"><SocialLinks socials={socials} /></div></Reveal>
        </div>
      </div>
      <div aria-hidden="true" className="absolute inset-x-0 bottom-0" style={strip("hills-far")} />
      <div aria-hidden="true" className="absolute inset-x-0 bottom-0" style={strip("hills-near")} />
      <img src={asset("/art/ship.png")} alt="" loading="lazy" width="192" height="124" className="pixelated absolute bottom-[70px] left-1/2 h-[124px] w-[192px] sm:ml-[160px] max-sm:-translate-x-1/2" />
      <footer className="absolute inset-x-0 bottom-0 z-10 pb-4 text-center text-[15px] text-pale"><p className="wrap whitespace-pre-line">{t["footer.text"]}</p></footer>
    </section>
  );
}
