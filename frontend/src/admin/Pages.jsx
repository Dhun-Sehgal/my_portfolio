import { useEffect, useState } from "react";
import { api, setCsrf } from "./api";
import { useAdmin } from "./context";
import { Field, UploadButton } from "./fields";
import { Confirm, Panel } from "./parts";

const when = (iso) => new Date(iso).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });

export function Overview({ go }) {
  const { collections: c, status, reload, toast } = useAdmin();
  const [versions, setVersions] = useState([]);
  const [chosen, setChosen] = useState(null);
  useEffect(() => { api("admin/versions").then(setVersions).catch(() => {}); }, [status.publishedAt]);

  const missing = c.projects.filter((p) => p.visible && !p.github_url && !p.demo_url && !p.report_url);
  const counts = [["Projects", c.projects.length, "projects"], ["Experience", c.experiences.length, "experience"], ["Technologies", c.skills.length, "toolbox"], ["Learning goals", c.goals.length, "exploring"]];
  const restore = async (v) => {
    try { await api(`admin/versions/${v.id}/restore`, "POST"); await reload(); toast("Restored as your draft. Preview it, then publish."); }
    catch (e) { toast(e.message, true); }
  };
  return (
    <div className="space-y-6">
      <Panel title="Your website" accent="mint">
        <p className="text-lg">{status.changed.length ? <>Changes waiting to be published: <strong>{status.changed.join(", ")}</strong>.</> : "The website is up to date with your draft."}</p>
        {status.publishedAt && <p className="mt-1 text-soft">Last published {when(status.publishedAt)}.</p>}
      </Panel>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {counts.map(([name, n, page]) => <button key={name} type="button" onClick={() => go(page)} className="frame-flat bg-paper p-5 text-left hover:bg-butter"><span className="block font-pixel text-5xl leading-none">{n}</span><span className="font-semibold">{name}</span></button>)}
      </div>
      {missing.length > 0 && (
        <Panel title="Projects without a link" accent="butter">
          <p className="mb-3">Visitors can't open the code, demo or report for these yet.</p>
          <ul className="space-y-1">{missing.map((p) => <li key={p.id}><button type="button" className="py-1 font-semibold text-violet underline" onClick={() => go("projects", "projects", p.id)}>{p.title}</button></li>)}</ul>
        </Panel>
      )}
      <Panel title="Earlier versions">
        <p className="mb-3">Each time you publish, a copy is kept (the latest 30). Restoring one replaces your draft; the website changes only when you publish.</p>
        <ul>{versions.map((v, i) => <li key={v.id} className="flex items-center justify-between gap-3 border-t-2 border-pale py-2"><span>{when(v.createdAt)}{i === 0 && <span className="ml-2 bg-mint px-2 py-0.5 text-sm">Live now</span>}</span><button type="button" className="px-2 py-1 font-semibold text-violet hover:underline" onClick={() => setChosen(v)}>Restore</button></li>)}</ul>
      </Panel>
      {chosen && <Confirm title="Restore this version?" action="Restore" onClose={() => setChosen(null)} onYes={() => restore(chosen)} body={`Your current draft will be replaced with the version from ${when(chosen.createdAt)}. Unpublished changes will be lost.`} />}
    </div>
  );
}

export function Images() {
  const { media, removeMedia, toast } = useAdmin();
  const [doomed, setDoomed] = useState(null);
  const remove = async (m) => { try { await api(`admin/media/${m.id}`, "DELETE"); removeMedia(m.id); toast("File deleted."); } catch (e) { toast(e.message, true); } };
  return (
    <Panel title="Images and files" action={<UploadButton />}>
      <p className="mb-5 text-soft">PNG, JPEG, WebP or GIF, up to 8 MB. Location data and other hidden details are removed. Images stay private until a published page uses them.</p>
      {!media.length && <p>No uploads yet.</p>}
      <ul className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {media.map((m) => (
          <li key={m.id} className="border-2 border-ink/20 p-2">
            {m.pdf ? <span className="grid aspect-video w-full place-items-center bg-pale font-pixel text-4xl">PDF</span> : <img src={m.url} alt="" loading="lazy" className="aspect-video w-full bg-pale object-contain" />}
            <p className="mt-2 truncate font-semibold">{m.filename}</p>
            <div className="flex justify-between text-sm"><span className="text-soft">{!m.pdf && `${m.width} × ${m.height}, `}{Math.max(1, Math.round(m.size / 1024))} KB</span><button type="button" className="font-semibold text-violet hover:underline" onClick={() => setDoomed(m)} aria-label={`Delete ${m.filename}`}>Delete</button></div>
          </li>
        ))}
      </ul>
      {doomed && <Confirm title="Delete this file?" action="Delete" onClose={() => setDoomed(null)} onYes={() => remove(doomed)} body={`“${doomed.filename}” will be deleted. This can't be undone.`} />}
    </Panel>
  );
}

export function Account() {
  const { toast, email } = useAdmin();
  const [f, setF] = useState({ current: "", new: "", again: "" });
  const [errors, setErrors] = useState({});
  const submit = async (e) => {
    e.preventDefault();
    if (f.new !== f.again) return setErrors({ again: "The new passwords don't match." });
    setErrors({});
    try { const r = await api("admin/password", "PUT", { current: f.current, new: f.new }); setCsrf(r.csrf); setF({ current: "", new: "", again: "" }); toast("Password changed. Other devices were logged out."); }
    catch (err) { setErrors(err.fields || {}); toast(err.message, true); }
  };
  const row = (k, label, auto) => (
    <div><label htmlFor={k} className="mb-1.5 block font-semibold">{label}</label>
      <input id={k} type="password" autoComplete={auto} value={f[k]} onChange={(e) => setF({ ...f, [k]: e.target.value })} className="block w-full max-w-md border-2 border-ink/35 bg-white px-3 py-2" />
      {errors[k] && <p className="mt-1 text-sm font-semibold text-[#a81d4c]">{errors[k]}</p>}</div>
  );
  return (
    <Panel title="Account">
      <p className="mb-6">Logged in as <strong>{email}</strong>.</p>
      <form onSubmit={submit} className="space-y-5">
        {row("current", "Current password", "current-password")}{row("new", "New password (at least 12 characters)", "new-password")}{row("again", "New password again", "new-password")}
        <button className="btn btn-sm" disabled={!f.current || !f.new || !f.again}>Change password</button>
      </form>
    </Panel>
  );
}
