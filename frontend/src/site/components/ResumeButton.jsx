import { asset } from "../../shared/asset";
import { Glyph } from "../../shared/Icon";

/** Hidden when no resume is set in the dashboard. */
export default function ResumeButton({ t, className = "" }) {
  const file = t["resume.file"];
  if (!file) return null;
  const name = file.startsWith("/files/") ? file.split("/").pop() : `${t["profile.name"].replace(/\s+/g, "_")}_Resume.pdf`;
  const save = (e) => globalThis.__DOWNLOAD__?.(e, asset(file), name); // set only by the preview page
  return <a href={asset(file)} download={name} onClick={save} data-resume className={`btn ${className}`} style={{ "--face": "var(--color-cyan)" }}>{t["resume.label"]}<Glyph name="save" size={14} /></a>;
}
