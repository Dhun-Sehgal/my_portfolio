import { useMemo, useState } from "react";
import { Glyph, Icon } from "../shared/Icon";
import { api } from "./api";
import { useAdmin } from "./context";
import { Editor, blank } from "./Editor";
import { Confirm, Panel } from "./parts";

export function useCollection(name) {
  const { schema, collections, setState, toast } = useAdmin();
  const apply = (r) => setState((s) => ({ ...s, collections: { ...s.collections, [name]: r.items }, status: r.status }));
  const attempt = async (job, done) => { try { apply(await job()); done && toast(done); } catch (e) { toast(e.message, true); } };
  return {
    spec: schema.collections[name], items: collections[name],
    create: async (d) => { const r = await api(`admin/items/${name}`, "POST", d); apply(r); return r.id; },
    update: async (id, d) => apply(await api(`admin/items/${name}/${id}`, "PUT", d)),
    remove: (item, label) => attempt(() => api(`admin/items/${name}/${item.id}`, "DELETE"), `Deleted “${label}”. Publish to update the website.`),
    order: (ids) => attempt(() => api(`admin/order/${name}`, "PUT", ids)),
  };
}

/** A reorderable list; choosing an item hands over to the editor. */
export function Collection({ name, onEdit }) {
  const { spec, items, order, remove } = useCollection(name);
  const { collections } = useAdmin();
  const [doomed, setDoomed] = useState(null);
  const label = (x) => x[spec.name];
  const groups = name === "skills"
    ? collections.skill_categories.map((c) => ({ title: c.name, rows: items.filter((s) => s.category_id === c.id) }))
    : [{ rows: items }];

  const shift = (rows, i, by) => {
    const ids = items.map((x) => x.id), a = ids.indexOf(rows[i].id), b = ids.indexOf(rows[i + by].id);
    [ids[a], ids[b]] = [ids[b], ids[a]];
    order(ids);
  };
  const tool = "grid size-10 place-items-center border-2 border-ink/20 bg-white hover:border-ink disabled:opacity-30";

  return (
    <Panel title={spec.title} action={<button type="button" className="btn btn-sm" onClick={() => onEdit(name, "new")}><Glyph name="plus" size={11} />Add {spec.one}</button>}>
      {!items.length && <p className="text-soft">Nothing here yet. Add your first {spec.one}.</p>}
      {groups.map((g, gi) => (
        <div key={gi} className="not-first:mt-6">
          {g.title && <h3 className="mb-1 text-2xl text-violet">{g.title}</h3>}
          <ul>
            {g.rows.map((x, i) => (
              <li key={x.id} className="flex flex-wrap items-center gap-3 border-t-2 border-pale py-2.5">
                {x.icon ? <span className="grid size-11 shrink-0 place-items-center bg-indigo"><Icon name={x.icon} size={26} /></span> : x.cover ? <img src={x.cover} alt="" className="pixelated h-11 w-[78px] object-cover" /> : x.accent ? <span data-accent={x.accent} className="size-6 bg-(--accent)" /> : null}
                <button type="button" onClick={() => onEdit(name, x.id)} className="min-w-0 flex-1 basis-40 py-1 text-left font-semibold hover:text-violet hover:underline">
                  {label(x)}{x.featured && <span className="ml-2 bg-butter px-2 py-0.5 text-sm font-medium">Featured</span>}{!x.visible && <span className="ml-2 bg-pale px-2 py-0.5 text-sm font-medium">Hidden</span>}
                </button>
                <div className="flex gap-1">
                  <button type="button" className={tool} disabled={i === 0} onClick={() => shift(g.rows, i, -1)} aria-label={`Move ${label(x)} up`}><Glyph name="up" /></button>
                  <button type="button" className={tool} disabled={i === g.rows.length - 1} onClick={() => shift(g.rows, i, 1)} aria-label={`Move ${label(x)} down`}><Glyph name="down" /></button>
                  <button type="button" className="border-2 border-ink/20 bg-white px-3 font-semibold hover:border-ink" onClick={() => onEdit(name, x.id)} aria-label={`Edit ${label(x)}`}>Edit</button>
                  <button type="button" className="border-2 border-ink/20 bg-white px-3 font-semibold hover:border-ink hover:bg-pink" onClick={() => setDoomed(x)} aria-label={`Delete ${label(x)}`}>Delete</button>
                </div>
              </li>
            ))}
          </ul>
        </div>
      ))}
      {doomed && <Confirm title={`Delete this ${spec.one}?`} action="Delete" onClose={() => setDoomed(null)} onYes={() => remove(doomed, label(doomed))}
        body={`“${label(doomed)}” will be removed from your draft, and from the website the next time you publish.`} />}
    </Panel>
  );
}

export function ItemEditor({ name, id, onDone, onCreated }) {
  const { spec, items, create, update } = useCollection(name);
  const { collections } = useAdmin();
  const item = items.find((x) => x.id === id);
  const isNew = id === "new";
  const initial = useMemo(() => {
    if (isNew) return blank(spec.fields, collections.skill_categories);
    const { id: _, ...rest } = item || {};
    return rest;
  }, [item, isNew]);
  if (!isNew && !item) return <p>This {spec.one} no longer exists. <button className="font-semibold text-violet underline" onClick={onDone}>Back to list</button></p>;
  return <Editor key={`${name}-${id}`} isNew={isNew} title={isNew ? `New ${spec.one}` : item[spec.name]} fields={spec.fields} initial={initial}
    save={async (form) => { if (isNew) onCreated(await create(form)); else await update(id, form); }} onCancel={onDone} />;
}
