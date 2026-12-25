import { useState } from "react";
import { LazyMotion, MotionConfig, domMax } from "motion/react";
import Nav from "./components/Nav";
import Alien from "./components/Alien";
import ProjectDialog from "./components/ProjectDialog";
import { Dissolve } from "./components/Scenery";
import Hero from "./sections/Hero";
import About from "./sections/About";
import Projects from "./sections/Projects";
import Experience from "./sections/Experience";
import Toolbox from "./sections/Toolbox";
import Exploring from "./sections/Exploring";
import Contact from "./sections/Contact";

/** One sky, one day: dawn at the top of the page, night at the bottom. */
export default function Site({ data }) {
  const [open, setOpen] = useState(null);
  const t = data.text;
  return (
    <LazyMotion features={domMax} strict>
      <MotionConfig reducedMotion="user">
        <a href="#projects" className="btn sr-only z-50 focus:not-sr-only focus:fixed focus:left-3 focus:top-3">Skip to projects</a>
        <Nav t={t} />
        <main>
          <Hero t={t} />
          <About t={t} socials={data.socials} />
          <Dissolve from="var(--color-pale)" to="var(--color-day)" />
          <Projects t={t} projects={data.projects} onOpen={setOpen} />
          <Dissolve from="var(--color-day)" to="var(--color-gold)" />
          <Experience t={t} items={data.experiences} />
          <Dissolve from="var(--color-gold)" to="var(--color-rose)" />
          <Dissolve from="var(--color-rose)" to="var(--color-dusk)" />
          <Toolbox t={t} categories={data.toolbox} />
          <Dissolve from="var(--color-dusk)" to="var(--color-deep)" />
          <Exploring t={t} goals={data.goals} />
          <Dissolve from="var(--color-deep)" to="var(--color-ink)" />
          <Contact t={t} socials={data.socials} />
        </main>
        <ProjectDialog project={open} t={t} onClose={() => setOpen(null)} />
        {t["alien.enabled"] && <Alien t={t} />}
      </MotionConfig>
    </LazyMotion>
  );
}
