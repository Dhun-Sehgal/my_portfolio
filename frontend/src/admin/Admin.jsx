import { useCallback, useEffect, useRef, useState } from "react";
import { Glyph } from "../shared/Icon";
import { api, setCsrf } from "./api";
import { AdminContext } from "./context";
import { Collection, ItemEditor } from "./Collection";
import { TextEditor } from "./Editor";
import { Account, Images, Overview } from "./Pages";
import { Confirm } from "./parts";

/** Sidebar entries. `lists` are collections, `text` is a group of single fields. */
const PAGES = [
  { id: "overview", title: "Overview" },
  { id: "home", title: "Home", text: "home" },
  { id: "about", title: "About me", text: "about", lists: ["socials"] },
  { id: "projects", title: "Projects", text: "projects", lists: ["projects"] },
  { id: "experience", title: "Experience", text: "experience", lists: ["experiences"] },
  { id: "toolbox", title: "Toolbox", text: "toolbox", lists: ["skills", "skill_categories"] },
  { id: "exploring", title: "Currently exploring", text: "exploring", lists: ["goals"] },
  { id: "contact", title: "Contact and footer", text: "contact" },
  { id: "navigation", title: "Navigation and sharing", text: "navigation" },
  { id: "alien", title: "Alien companion", text: "alien" },
  { id: "images", title: "Images" },
  { id: "account", title: "Account" },
];

const parse = () => {
  const [, , page = "overview", list, id] = location.pathname.split("/");
  return { page: PAGES.some((p) => p.id === page) ? page : "overview", list, id: id === "new" ? "new" : id ? Number(id) : undefined };
};

function Login({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const submit = async (e) => {
    e.preventDefault(); setBusy(true); setError("");
    try { onLogin(await api("auth/login", "POST", { email, password })); }
    catch (err) { setError(err.message); setBusy(false); }
  };
  const box = "mt-1.5 block w-full border-2 border-ink/40 bg-white px-3 py-2.5";
  return (
    <main className="grid min-h-svh place-items-center bg-ink p-4" style={{ background: "url(/art/stars.png) center / 1440px 780px var(--color-ink)", imageRendering: "pixelated" }}>
      <div className="frame w-full max-w-sm bg-paper [--line:var(--color-violet)]">
        <div className="titlebar"><h1 className="text-2xl">Portfolio dashboard</h1></div>
        <form onSubmit={submit} className="space-y-5 p-6">
          <label className="block font-semibold">Email<input type="email" autoComplete="username" required value={email} onChange={(e) => setEmail(e.target.value)} className={box} /></label>
          <label className="block font-semibold">Password<input type="password" autoComplete="current-password" required value={password} onChange={(e) => setPassword(e.target.value)} className={box} /></label>
          <p role="alert" className="font-semibold text-[#a81d4c] empty:hidden">{error}</p>
          <button className="btn w-[calc(100%-6px)]" style={{ "--face": "var(--color-butter)" }} disabled={busy}>{busy ? "Logging in…" : "Log in"}</button>
        </form>
      </div>
      <p className="self-start pt-4"><a href="/" className="on-dark text-pale underline">Back to the portfolio</a></p>
    </main>
  );
}

function Preview({ onClose, onPublish, dirty }) {
  const [width, setWidth] = useState("100%");
  return (
    <div className="fixed inset-0 z-50 flex flex-col bg-deep" role="dialog" aria-modal="true" aria-label="Preview of your draft">
      <div className="on-dark flex flex-wrap items-center gap-2 border-b-[3px] border-violet bg-ink px-4 py-2 text-paper">
        <p className="mr-auto font-pixel text-2xl leading-none">Preview of your draft</p>
        {[["Desktop", "100%"], ["Tablet", "820px"], ["Phone", "390px"]].map(([n, w]) => <button key={n} type="button" aria-pressed={w === width} onClick={() => setWidth(w)} className="px-3 py-2 font-semibold aria-pressed:bg-butter aria-pressed:text-ink max-sm:hidden">{n}</button>)}
        <button type="button" className="btn btn-sm" autoFocus onClick={onClose}>Back to editing</button>
        <button type="button" className="btn btn-sm" style={{ "--face": "var(--color-mint)" }} disabled={!dirty} onClick={onPublish}>{dirty ? "Publish" : "Published"}</button>
      </div>
      <iframe title="Draft website" src="/admin/preview" className="mx-auto w-full flex-1 bg-ink" style={{ maxWidth: width }} />
    </div>
  );
}

function Dashboard({ email, onLogout }) {
  const [state, setState] = useState(null);
  const [error, setError] = useState("");
  const [route, setRoute] = useState(parse);
  const [toasts, setToasts] = useState([]);
  const [previewing, setPreviewing] = useState(false);
  const [menu, setMenu] = useState(false);
  const [leaving, setLeaving] = useState(null);
  const unsaved = useRef(false);

  const toast = useCallback((message, bad) => {
    const id = Math.random();
    setToasts((t) => [...t.slice(-2), { id, message, bad }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), bad ? 8000 : 4500);
  }, []);
  const reload = useCallback(() => api("admin/state").then(setState), []);
  useEffect(() => { reload().catch((e) => setError(e.message)); }, []);

  const setUnsaved = useCallback((v) => { unsaved.current = v; }, []);
  const show = (path) => { history.pushState(null, "", path); setRoute(parse()); setMenu(false); scrollTo({ top: 0, behavior: "instant" }); };
  const guard = (job) => (unsaved.current ? setLeaving(() => job) : job());
  const go = (page, list, id) => guard(() => show(["/admin", page, list, id].filter((x) => x !== undefined).join("/")));

  useEffect(() => {
    const back = () => { unsaved.current = false; setRoute(parse()); };
    const close = (e) => { if (unsaved.current) e.preventDefault(); };
    addEventListener("popstate", back); addEventListener("beforeunload", close);
    return () => { removeEventListener("popstate", back); removeEventListener("beforeunload", close); };
  }, []);

  if (!state) return <div className="grid min-h-svh place-items-center">{error ? <p>{error} <button className="btn btn-sm" onClick={() => location.reload()}>Try again</button></p> : <p>Loading your content…</p>}</div>;

  const publish = async () => {
    try { const r = await api("admin/publish", "POST"); setState((s) => ({ ...s, status: r.status })); toast("Published. Your website is updated."); }
    catch (e) { toast(e.message, true); }
  };
  const dirty = state.status.changed.length > 0;
  const page = PAGES.find((p) => p.id === route.page);
  const editing = page.lists?.includes(route.list) && route.id !== undefined;
  const value = {
    ...state, email, setState, toast, reload, publish, setUnsaved, preview: () => setPreviewing(true),
    addMedia: (m) => setState((s) => ({ ...s, media: [m, ...s.media] })),
    removeMedia: (id) => setState((s) => ({ ...s, media: s.media.filter((x) => x.id !== id) })),
  };

  return (
    <AdminContext.Provider value={value}>
      <div className="min-h-svh lg:grid lg:grid-cols-[250px_minmax(0,1fr)]">
        <aside className="on-dark bg-ink text-pale lg:sticky lg:top-0 lg:h-svh lg:overflow-y-auto">
          <div className="flex items-center gap-3 px-5 py-4 font-pixel text-[28px] leading-none text-paper">
            <img src="/art/favicon.png" alt="" width="36" height="36" className="pixelated size-9" />Dashboard
            <button type="button" className="ml-auto grid size-11 place-items-center lg:hidden" aria-expanded={menu} aria-label="Sections" onClick={() => setMenu(!menu)}><Glyph name={menu ? "close" : "menu"} size={20} /></button>
          </div>
          <nav aria-label="Dashboard" className={`pb-6 ${menu ? "" : "max-lg:hidden"}`}>
            <ul>{PAGES.map((p) => <li key={p.id}><button type="button" onClick={() => go(p.id)} aria-current={p.id === page.id ? "page" : undefined} className="w-full px-5 py-2 text-left font-medium hover:bg-deep aria-[current]:bg-butter aria-[current]:text-ink">{p.title}</button></li>)}</ul>
            <button type="button" className="mt-4 px-5 py-2 underline" onClick={() => guard(async () => { try { await api("auth/logout", "POST"); } catch { /* already logged out */ } onLogout(); })}>Log out</button>
          </nav>
        </aside>
        <div className="min-w-0">
          <header className="sticky top-0 z-20 flex flex-wrap items-center gap-3 border-b-[3px] border-ink bg-paper px-4 py-2 sm:px-8">
            <p className="mr-auto text-[15px]">{dirty ? <><strong>Unpublished changes</strong>: {state.status.changed.join(", ")}</> : "Everything is published."}</p>
            <a href="/" target="_blank" rel="noreferrer" className="px-2 font-semibold text-violet hover:underline">View website</a>
            <button type="button" className="btn btn-sm" onClick={() => guard(() => setPreviewing(true))}>Preview</button>
            <button type="button" className="btn btn-sm" style={{ "--face": "var(--color-mint)" }} disabled={!dirty} onClick={() => guard(publish)}>Publish</button>
          </header>
          <main className="mx-auto max-w-[940px] space-y-8 px-4 pb-16 pt-8 sm:px-8">
            <h1 className="text-5xl">{page.title}</h1>
            {page.id === "overview" && <Overview go={go} />}
            {page.id === "images" && <Images />}
            {page.id === "account" && <Account />}
            {editing ? (
              <ItemEditor name={route.list} id={route.id} onDone={() => go(page.id)} onCreated={(id) => { unsaved.current = false; history.replaceState(null, "", `/admin/${page.id}/${route.list}/${id}`); setRoute(parse()); }} />
            ) : (
              <>{page.lists?.map((n) => <Collection key={n} name={n} onEdit={(list, id) => go(page.id, list, id)} />)}{page.text && <TextEditor group={page.text} />}</>
            )}
          </main>
        </div>
      </div>
      {previewing && <Preview dirty={dirty} onPublish={publish} onClose={() => setPreviewing(false)} />}
      {leaving && <Confirm title="Leave without saving?" action="Discard edits" body="Your unsaved edits on this page will be lost." onClose={() => setLeaving(null)} onYes={() => { unsaved.current = false; leaving(); }} />}
      <div aria-live="polite" className="pointer-events-none fixed bottom-20 right-4 z-[60] w-[min(380px,calc(100vw-32px))] space-y-3">
        {toasts.map((t) => <p key={t.id} className="frame px-4 py-3 font-semibold" style={{ background: t.bad ? "var(--color-pink)" : "var(--color-mint)" }}>{t.message}</p>)}
      </div>
    </AdminContext.Provider>
  );
}

export default function Admin() {
  const [me, setMe] = useState(null);
  const accept = (m) => { setCsrf(m.csrf); setMe(m); };
  useEffect(() => {
    document.title = "Portfolio dashboard";
    api("auth/me").then(accept).catch(() => setMe({ loggedIn: false }));
    const out = () => setMe({ loggedIn: false });
    addEventListener("logged-out", out);
    return () => removeEventListener("logged-out", out);
  }, []);
  if (!me) return <p className="p-8">Loading…</p>;
  return me.loggedIn ? <Dashboard email={me.email} onLogout={() => { setCsrf(""); setMe({ loggedIn: false }); }} /> : <Login onLogin={accept} />;
}
