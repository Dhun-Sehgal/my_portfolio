import { useEffect, useRef } from "react";
import { Glyph } from "../shared/Icon";

export function Dialog({ title, onClose, children, narrow }) {
  const ref = useRef(null);
  useEffect(() => { const d = ref.current; if (!d.open) d.showModal(); return () => d.close(); }, []);
  return (
    <dialog ref={ref} aria-label={title} onCancel={(e) => { e.preventDefault(); onClose(); }} onClick={(e) => e.target === ref.current && onClose()}
      className={`sheet m-auto bg-transparent p-1.5 ${narrow ? "w-[min(460px,calc(100vw-20px))]" : "w-[min(860px,calc(100vw-20px))]"}`}>
      <div className="frame bg-paper">
        <div className="titlebar"><h2 className="text-2xl">{title}</h2><button type="button" onClick={onClose} aria-label="Close" className="grid size-9 place-items-center"><Glyph name="close" /></button></div>
        <div className="max-h-[75dvh] overflow-y-auto p-5 sm:p-7">{children}</div>
      </div>
    </dialog>
  );
}

export function Confirm({ title, body, action, onYes, onClose }) {
  return (
    <Dialog narrow title={title} onClose={onClose}>
      <p className="mb-6">{body}</p>
      <div className="flex flex-wrap justify-end gap-3">
        <button type="button" className="btn btn-sm" autoFocus onClick={onClose}>Cancel</button>
        <button type="button" className="btn btn-sm" style={{ "--face": "var(--color-pink)" }} onClick={() => { onClose(); onYes(); }}>{action}</button>
      </div>
    </Dialog>
  );
}

export const Panel = ({ title, children, action, accent = "lavender" }) => (
  <section data-accent={accent} className="frame-flat bg-paper [--line:color-mix(in_srgb,var(--color-ink)_80%,white)]">
    {title && <div className="titlebar"><h2 className="text-2xl">{title}</h2>{action}</div>}
    <div className="p-5 sm:p-7">{children}</div>
  </section>
);
