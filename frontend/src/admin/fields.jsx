import { useId, useRef, useState } from "react";
import { Glyph, Icon } from "../shared/Icon";
import { api } from "./api";
import { useAdmin } from "./context";
import { Dialog } from "./parts";

const input = "block w-full border-2 border-ink/35 bg-white px-3 py-2 text-[16px] hover:border-ink/60 focus:border-violet focus:outline-none focus:ring-3 focus:ring-lav aria-invalid:border-[#c22a5f]";
const small = "grid size-10 shrink-0 place-items-center border-2 border-ink/25 bg-white hover:border-ink disabled:opacity-30";

const move = (list, i, by) => { const next = [...list]; [next[i], next[i + by]] = [next[i + by], next[i]]; return next; };
const swap = (list, i, v) => list.map((x, j) => (j === i ? v : x));
const drop = (list, i) => list.filter((_, j) => j !== i);

function RowTools({ list, i, onChange, name }) {
  return (
    <div className="flex gap-1">
      <button type="button" className={small} disabled={i === 0} onClick={() => onChange(move(list, i, -1))} aria-label={`Move ${name} ${i + 1} up`}><Glyph name="up" /></button>
      <button type="button" className={small} disabled={i === list.length - 1} onClick={() => onChange(move(list, i, 1))} aria-label={`Move ${name} ${i + 1} down`}><Glyph name="down" /></button>
      <button type="button" className={small} onClick={() => onChange(drop(list, i))} aria-label={`Remove ${name} ${i + 1}`}><Glyph name="close" /></button>
    </div>
  );
}
const Add = ({ onClick, children }) => <button type="button" onClick={onClick} className="mt-1 flex items-center gap-2 py-2 font-semibold text-violet hover:underline"><Glyph name="plus" size={12} />{children}</button>;

function ListInput({ value, onChange, field }) {
  return (
    <div className="space-y-2">
      {value.map((x, i) => (
        <div key={i} className="flex flex-wrap items-start gap-2 sm:flex-nowrap">
          <textarea rows={Math.max(1, Math.ceil(x.length / 75))} aria-label={`${field.label} ${i + 1}`} className={input} value={x} onChange={(e) => onChange(swap(value, i, e.target.value))} />
          <RowTools list={value} i={i} onChange={onChange} name="item" />
        </div>
      ))}
      <Add onClick={() => onChange([...value, ""])}>Add an item</Add>
    </div>
  );
}

function TagsInput({ value, onChange, id }) {
  const [text, setText] = useState("");
  const add = () => {
    const fresh = text.split(",").map((s) => s.trim()).filter((s) => s && !value.includes(s));
    if (fresh.length) onChange([...value, ...fresh]);
    setText("");
  };
  return (
    <div>
      <ul className="mb-2 flex flex-wrap gap-2">
        {value.map((x, i) => (
          <li key={x} className="flex items-center bg-pale">
            {i > 0 && <button type="button" className="py-1.5 pl-2 text-soft hover:text-ink" onClick={() => onChange(move(value, i, -1))} aria-label={`Move ${x} earlier`}><Glyph name="up" size={11} className="-rotate-90" /></button>}
            <span className="px-2 py-1 text-[15px] font-medium">{x}</span>
            <button type="button" className="px-2 py-2.5 hover:bg-pink" onClick={() => onChange(drop(value, i))} aria-label={`Remove ${x}`}><Glyph name="close" size={10} /></button>
          </li>
        ))}
      </ul>
      <div className="flex gap-2">
        <input id={id} className={input} value={text} placeholder="Type a name, then press Enter" onChange={(e) => setText(e.target.value)} onBlur={add}
          onKeyDown={(e) => { if (e.key === "Enter" || e.key === ",") { e.preventDefault(); add(); } }} />
        <button type="button" className="btn btn-sm shrink-0" onClick={add}>Add</button>
      </div>
    </div>
  );
}

function PairsInput({ value, onChange, metrics }) {
  const set = (i, k, v) => onChange(swap(value, i, { ...value[i], [k]: v }));
  return (
    <div className="space-y-3">
      {value.map((x, i) => (
        <div key={i} className="flex flex-wrap items-end gap-2 border-b-2 border-pale pb-3">
          <label className="min-w-36 flex-1 text-sm text-soft">Label<input className={input} value={x.label} onChange={(e) => set(i, "label", e.target.value)} /></label>
          <label className="min-w-28 flex-1 text-sm text-soft">Value<input className={input} value={x.value} onChange={(e) => set(i, "value", e.target.value)} /></label>
          {metrics && <>
            <label className="min-w-28 flex-1 text-sm text-soft">Group (optional)<input className={input} value={x.group} onChange={(e) => set(i, "group", e.target.value)} /></label>
            <label className="flex h-11 items-center gap-2 text-sm"><input type="checkbox" className="size-5 accent-violet" checked={x.card} onChange={(e) => set(i, "card", e.target.checked)} />On card</label>
          </>}
          <RowTools list={value} i={i} onChange={onChange} name="figure" />
        </div>
      ))}
      <Add onClick={() => onChange([...value, metrics ? { label: "", value: "", group: "", card: false } : { label: "", value: "" }])}>Add a row</Add>
    </div>
  );
}

export function UploadButton({ onDone, children = "Upload an image", pdf }) {
  const file = useRef(null);
  const [busy, setBusy] = useState(false);
  const { toast, addMedia } = useAdmin();
  const send = async (e) => {
    const chosen = e.target.files[0];
    e.target.value = "";
    if (!chosen) return;
    setBusy(true);
    try {
      const form = new FormData();
      form.append("file", chosen);
      if (pdf) form.append("kind", "pdf");
      const item = await api("admin/media", "POST", form);
      addMedia(item);
      toast(pdf ? "PDF uploaded." : "Image uploaded.");
      onDone?.(item);
    } catch (err) { toast(err.message, true); }
    setBusy(false);
  };
  return <>
    <input ref={file} type="file" accept={pdf ? "application/pdf" : "image/png,image/jpeg,image/webp,image/gif"} hidden onChange={send} data-testid="upload" />
    <button type="button" className="btn btn-sm" disabled={busy} onClick={() => file.current.click()}>{busy ? "Uploading…" : children}</button>
  </>;
}

const ART = ["portrait", "covers/data-detective", "covers/ecg", "covers/comments", "covers/mcq", "covers/parking", "covers/trek"].map((x) => `/art/${x}.png`);

function ImagePicker({ onPick, onClose }) {
  const { media } = useAdmin();
  const tile = (url, name) => (
    <button key={url} type="button" onClick={() => onPick(url)} aria-label={`Use ${name}`} className="border-2 border-ink/20 bg-pale p-1 hover:border-violet">
      <img src={url} alt="" loading="lazy" className="pixelated aspect-video w-full object-contain" /><span className="block truncate pt-1 text-sm">{name}</span>
    </button>
  );
  return (
    <Dialog title="Choose an image" onClose={onClose}>
      <div className="mb-5 flex flex-wrap items-center gap-4"><UploadButton onDone={(m) => onPick(m.url)} /><span className="text-sm text-soft">PNG, JPEG, WebP or GIF, up to 8 MB</span></div>
      {media.some((m) => !m.pdf) && <><h3 className="mb-2 text-2xl">Your images</h3><div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-4">{media.filter((m) => !m.pdf).map((m) => tile(m.url, m.filename))}</div></>}
      <h3 className="mb-2 text-2xl">Built-in pixel art</h3>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">{ART.map((u) => tile(u, u.split("/").pop().replace(".png", "").replace("-", " ")))}</div>
    </Dialog>
  );
}

function ImageInput({ value, onChange }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="flex flex-wrap items-center gap-4">
      {value ? <img src={value} alt="Current choice" className="pixelated h-24 w-40 border-2 border-ink/30 bg-pale object-contain" /> : <span className="grid h-24 w-40 place-items-center border-2 border-dashed border-ink/30 text-sm text-soft">No image</span>}
      <button type="button" className="btn btn-sm" onClick={() => setOpen(true)}>{value ? "Change" : "Choose"}</button>
      {value && <button type="button" className="font-semibold text-violet hover:underline" onClick={() => onChange("")}>Remove</button>}
      {open && <ImagePicker onClose={() => setOpen(false)} onPick={(u) => { onChange(u); setOpen(false); }} />}
    </div>
  );
}

function PdfInput({ value, onChange }) {
  const { media } = useAdmin();
  const name = media.find((m) => m.url === value)?.filename || value.split("/").pop();
  return (
    <div className="flex flex-wrap items-center gap-4">
      {value ? <a href={value} download className="font-semibold text-violet underline">{name}</a> : <span className="text-soft">No resume added</span>}
      <UploadButton pdf onDone={(m) => onChange(m.url)}>{value ? "Replace PDF" : "Upload PDF"}</UploadButton>
      {value && <button type="button" className="font-semibold text-violet hover:underline" onClick={() => onChange("")}>Remove</button>}
    </div>
  );
}

function ImagesInput({ value, onChange }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="space-y-2">
      {value.map((u, i) => <div key={u + i} className="flex items-center gap-3"><img src={u} alt={`Screenshot ${i + 1}`} className="h-16 w-28 border-2 border-ink/30 bg-pale object-contain" /><RowTools list={value} i={i} onChange={onChange} name="screenshot" /></div>)}
      <Add onClick={() => setOpen(true)}>Add a screenshot</Add>
      {open && <ImagePicker onClose={() => setOpen(false)} onPick={(u) => { onChange([...value, u]); setOpen(false); }} />}
    </div>
  );
}

function IconInput({ value, onChange }) {
  const { schema } = useAdmin();
  const [open, setOpen] = useState(false);
  return (
    <div className="flex flex-wrap items-center gap-4">
      <span className="grid size-14 place-items-center bg-indigo"><Icon name={value} size={32} /></span>
      <button type="button" className="btn btn-sm" onClick={() => setOpen(true)}>Change icon</button>
      {open && (
        <Dialog title="Choose an icon" onClose={() => setOpen(false)}>
          <div className="mb-5"><UploadButton onDone={(m) => { onChange(m.url); setOpen(false); }}>Upload my own</UploadButton></div>
          <div className="grid grid-cols-[repeat(auto-fill,minmax(92px,1fr))] gap-2">
            {schema.icons.map((n) => <button key={n} type="button" onClick={() => { onChange(n); setOpen(false); }} aria-pressed={n === value} className="flex flex-col items-center gap-1.5 border-2 border-transparent bg-pale p-3 text-sm hover:border-violet aria-pressed:bg-butter"><Icon name={n} size={32} />{n}</button>)}
          </div>
        </Dialog>
      )}
    </div>
  );
}

function Control({ field, value, onChange, id, bad }) {
  const { schema, collections } = useAdmin();
  const common = { id, className: input, value: value ?? "", onChange: (e) => onChange(e.target.value), "aria-invalid": bad || undefined, "aria-describedby": `${id}-note` };
  switch (field.type) {
    case "area": return <textarea {...common} rows={Math.min(12, Math.max(3, Math.ceil((value || "").length / 80) + (value || "").split("\n").length - 1))} />;
    case "list": return <ListInput {...{ value, onChange, field }} />;
    case "tags": return <TagsInput {...{ value, onChange, id }} />;
    case "pairs": return <PairsInput {...{ value, onChange }} />;
    case "metrics": return <PairsInput metrics {...{ value, onChange }} />;
    case "image": return <ImageInput {...{ value, onChange }} />;
    case "pdf": return <PdfInput {...{ value, onChange }} />;
    case "images": return <ImagesInput {...{ value, onChange }} />;
    case "icon": return <IconInput {...{ value, onChange }} />;
    case "percent": return <input {...common} inputMode="decimal" className={`${input} !w-32`} />;
    case "category": return <select {...common} onChange={(e) => onChange(Number(e.target.value))}>{collections.skill_categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select>;
    case "accent": return (
      <div role="radiogroup" aria-label={field.label} className="flex flex-wrap gap-2">
        {schema.accents.map((a) => <button key={a} type="button" role="radio" aria-checked={a === value} aria-label={a} title={a} data-accent={a} onClick={() => onChange(a)} className="size-11 border-2 border-ink/25 bg-(--accent) aria-checked:border-[5px] aria-checked:border-ink" />)}
      </div>
    );
    default: return <input {...common} type={field.type === "email" ? "email" : "text"} inputMode={field.type === "url" ? "url" : undefined} placeholder={field.type === "url" ? "https://" : undefined} />;
  }
}

export function Field({ field, value, onChange, error }) {
  const id = useId();
  if (field.type === "bool") return (
    <label className="flex cursor-pointer items-start gap-3 py-1">
      <input type="checkbox" className="mt-0.5 size-6 accent-violet" checked={!!value} onChange={(e) => onChange(e.target.checked)} />
      <span><span className="font-semibold">{field.label}</span>{field.help && <span className="block text-sm text-soft">{field.help}</span>}</span>
    </label>
  );
  const simple = ["text", "area", "email", "url", "link", "percent", "category", "tags"].includes(field.type);
  const Label = simple ? "label" : "span";
  return (
    <div>
      <Label {...(simple && { htmlFor: id })} className="mb-1.5 block font-semibold">{field.label}</Label>
      <Control {...{ field, value, onChange, id }} bad={!!error} />
      <p id={`${id}-note`} className={`mt-1 text-sm ${error ? "font-semibold text-[#a81d4c]" : "text-soft"}`}>{error || field.help}</p>
    </div>
  );
}
