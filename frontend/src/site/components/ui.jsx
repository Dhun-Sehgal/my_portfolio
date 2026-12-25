import { m } from "motion/react";
import { Icon } from "../../shared/Icon";

/** Retro window: accent title bar, pixel frame. */
export function Window({ title, accent = "lavender", children, className = "", as: Tag = "div", ...rest }) {
  return (
    <Tag data-accent={accent} className={`frame bg-paper ${className}`} {...rest}>
      <div className="titlebar">
        <span>{title}</span>
        <span aria-hidden="true" className="flex shrink-0 gap-1.5">
          {["bg-paper", "bg-paper", "bg-ink"].map((c, i) => <i key={i} className={`size-2.5 ${c}`} />)}
        </span>
      </div>
      {children}
    </Tag>
  );
}

export function SectionHead({ title, intro, dark, children }) {
  return (
    <header className={`relative mb-10 sm:mb-14 ${dark ? "text-paper" : ""}`}>
      <h2 className="text-6xl sm:text-7xl">{title}</h2>
      {intro && <p className={`mt-3 max-w-[56ch] text-lg ${dark ? "text-pale" : ""}`}>{intro}</p>}
      {children}
    </header>
  );
}

/** Arrives in chunky steps, like a sprite, the first time it scrolls into view. */
export function Reveal({ children, delay = 0, className = "" }) {
  return (
    <m.div className={className} initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.12 }} transition={{ duration: 0.4, delay, ease: (v) => Math.ceil(v * 6) / 6 }}>
      {children}
    </m.div>
  );
}

export function Bullets({ items, className = "" }) {
  return (
    <ul className={`space-y-2.5 ${className}`}>
      {items.map((x, i) => (
        <li key={i} className="relative pl-6 before:absolute before:left-0 before:top-[0.55em] before:size-[9px] before:bg-(--accent) before:shadow-[0_0_0_2px_var(--color-ink)]">{x}</li>
      ))}
    </ul>
  );
}

export function Paragraphs({ text, className = "" }) {
  return text.split(/\n\s*\n/).map((p, i) => <p key={i} className={`mt-4 whitespace-pre-line first:mt-0 ${className}`}>{p}</p>);
}

export function SocialLinks({ socials, className = "" }) {
  return (
    <ul className={`flex flex-col ${className}`}>
      {socials.map((s) => (
        <li key={s.id}>
          <a href={s.url} {...(s.url.startsWith("mailto:") ? {} : { target: "_blank", rel: "noopener noreferrer" })}
            className="group flex items-center gap-4 px-4 py-3 hover:bg-pale">
            <Icon name={s.icon} size={32} className="transition-transform duration-150 ease-[steps(3)] group-hover:-translate-y-1" />
            <span className="min-w-0">
              <span className="block font-pixel text-2xl leading-none">{s.label}</span>
              {s.detail && <span className="block break-words text-[15px] text-soft">{s.detail}</span>}
            </span>
          </a>
        </li>
      ))}
    </ul>
  );
}
