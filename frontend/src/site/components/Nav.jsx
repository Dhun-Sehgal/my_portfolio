import { useEffect, useState } from "react";
import { asset } from "../../shared/asset";
import { m } from "motion/react";
import { Glyph } from "../../shared/Icon";

const LINKS = ["home", "about", "projects", "experience", "toolbox", "contact"];
// Exploring has no menu entry of its own, so Toolbox stays lit there.
const WATCH = [...LINKS.slice(0, 5), "exploring", "contact"];

export default function Nav({ t }) {
  const [active, setActive] = useState("home");
  const [open, setOpen] = useState(false);

  useEffect(() => {
    let frame = 0;
    const update = () => {
      frame = 0;
      const line = innerHeight * 0.38;
      const atEnd = innerHeight + scrollY >= document.documentElement.scrollHeight - 4;
      let now = "home";
      for (const id of WATCH) if ((document.getElementById(id)?.getBoundingClientRect().top ?? Infinity) <= line) now = id;
      now = atEnd ? "contact" : now === "exploring" ? "toolbox" : now;
      setActive((was) => {
        if (was !== now) dispatchEvent(new CustomEvent("alien", { detail: "section" }));
        return now;
      });
    };
    const queue = () => { frame ||= requestAnimationFrame(update); };
    update();
    addEventListener("scroll", queue, { passive: true });
    addEventListener("resize", queue);
    return () => { removeEventListener("scroll", queue); removeEventListener("resize", queue); cancelAnimationFrame(frame); };
  }, []);

  useEffect(() => {
    if (!open) return;
    const esc = (e) => e.key === "Escape" && setOpen(false);
    addEventListener("keydown", esc);
    return () => removeEventListener("keydown", esc);
  }, [open]);

  const link = (id, mobile) => (
    <li key={id}>
      <a href={`#${id}`} onClick={() => setOpen(false)} aria-current={active === id ? "location" : undefined}
        className={`relative block px-3.5 pb-1.5 pt-1 font-pixel text-2xl leading-7 ${mobile ? "py-3" : ""} ${active === id ? "text-ink" : "text-pale hover:text-butter"}`}>
        {active === id && <m.span layoutId={mobile ? "nav-m" : "nav"} className="absolute inset-0 bg-butter" transition={{ duration: 0.22, ease: (v) => Math.ceil(v * 6) / 6 }} />}
        <span className="relative">{t[`nav.${id}`]}</span>
      </a>
    </li>
  );

  return (
    <nav aria-label="Main" className="on-dark fixed inset-x-0 top-0 z-30 border-b-[3px] border-violet bg-ink">
      <div className="wrap flex h-[57px] items-center justify-between">
        <a href="#home" className="flex items-center gap-2.5 font-pixel text-3xl leading-none whitespace-nowrap text-paper">
          <img src={asset("/art/favicon.png")} alt="" width="34" height="34" className="pixelated size-[34px]" />{t["nav.brand"]}
        </a>
        <ul className="hidden gap-1 lg:flex">{LINKS.map((id) => link(id))}</ul>
        <button type="button" onClick={() => setOpen(!open)} aria-expanded={open} aria-controls="menu" aria-label={open ? "Close menu" : "Open menu"}
          className="grid size-11 place-items-center text-paper lg:hidden"><Glyph name={open ? "close" : "menu"} size={21} /></button>
      </div>
      {open && <ul id="menu" className="border-t-[3px] border-violet bg-ink px-3 py-3 lg:hidden">{LINKS.map((id) => link(id, true))}</ul>}
    </nav>
  );
}
