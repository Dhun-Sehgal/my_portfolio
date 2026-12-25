import { useEffect, useMemo, useState } from "react";
import { api } from "./api";
import { useAdmin } from "./context";
import { Field } from "./fields";
import { Panel } from "./parts";

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const BLANK = { list: [], tags: [], images: [], pairs: [], metrics: [], bool: false, accent: "lavender", icon: "code", percent: null };

export const blank = (fields, categories) =>
  Object.fromEntries(fields.map((f) => [f.key, f.type === "category" ? categories[0]?.id : f.default ?? BLANK[f.type] ?? ""]));

/** One form with save, save-and-preview and save-and-publish, used for every kind of content. */
export function Editor({ fields, initial, save, onCancel, title, isNew }) {
  const { publish, preview, toast, setUnsaved } = useAdmin();
  const [form, setForm] = useState(initial);
  const [errors, setErrors] = useState({});
  const [busy, setBusy] = useState(false);
  const changed = isNew || !same(form, initial);

  // `initial` changes after a save; pick up the server's cleaned-up version.
  const stamp = JSON.stringify(initial);
  useEffect(() => { setForm(initial); }, [stamp]);
  useEffect(() => { setUnsaved(!same(form, initial)); return () => setUnsaved(false); }, [form, stamp]);

  const groups = useMemo(() => {
    const m = new Map();
    for (const f of fields) m.set(f.group || title, [...(m.get(f.group || title) || []), f]);
    return [...m];
  }, [fields, title]);

  const submit = async (then) => {
    setBusy(true); setErrors({});
    try {
      if (changed) { await save(form); setUnsaved(false); }
      if (then) await then(); else toast("Draft saved. Publish when you're ready.");
    } catch (e) {
      setErrors(e.fields || {});
      const bad = fields.filter((f) => e.fields?.[f.key]).map((f) => f.label);
      toast(bad.length ? `Not saved. Check: ${bad.join(", ")}.` : e.message, true);
    }
    setBusy(false);
  };

  return (
    <form onSubmit={(e) => { e.preventDefault(); submit(); }} noValidate className="space-y-6">
      {groups.map(([name, list]) => (
        <Panel key={name} title={name}>
          <div className="space-y-6">{list.map((f) => <Field key={f.key} field={f} value={form[f.key]} error={errors[f.key]} onChange={(v) => setForm((x) => ({ ...x, [f.key]: v }))} />)}</div>
        </Panel>
      ))}
      <div className="sticky bottom-0 z-10 flex flex-wrap items-center gap-3 border-t-[3px] border-ink bg-pale py-3">
        <button className="btn btn-sm" disabled={busy || !changed}>Save draft</button>
        <button type="button" className="btn btn-sm" disabled={busy} onClick={() => submit(preview)}>{changed ? "Save and preview" : "Preview"}</button>
        <button type="button" className="btn btn-sm" style={{ "--face": "var(--color-mint)" }} disabled={busy} onClick={() => submit(publish)}>{changed ? "Save and publish" : "Publish"}</button>
        {onCancel && <button type="button" className="px-2 font-semibold text-violet hover:underline" onClick={onCancel}>Back to list</button>}
        <span role="status" className="text-sm text-soft">{busy ? "Saving…" : changed && !isNew ? "You have unsaved edits." : ""}</span>
      </div>
    </form>
  );
}

export function TextEditor({ group }) {
  const { schema, text, setState } = useAdmin();
  const g = schema.groups.find((x) => x.id === group);
  const initial = useMemo(() => Object.fromEntries(g.fields.map((f) => [f.key, text[f.key]])), [g, text]);
  const save = async (form) => { const r = await api("admin/text", "PUT", form); setState((s) => ({ ...s, text: r.text, status: r.status })); };
  return <Editor key={group} title={g.title} fields={g.fields} initial={initial} save={save} />;
}
