import { useEffect, useState } from "react";
import Site from "./Site";

/** The server embeds published content in the page; fetching is the fallback. */
function embedded(source) {
  if (source !== "/api/site") return null;
  const node = document.getElementById("site-data");
  return node ? JSON.parse(node.textContent) : null;
}

export default function SiteLoader({ source }) {
  const [data, setData] = useState(() => embedded(source));
  const [error, setError] = useState("");

  const load = () => {
    setError("");
    fetch(source, { credentials: "same-origin" })
      .then(async (r) => (r.ok ? r.json() : Promise.reject(new Error((await r.json()).error))))
      .then((d) => { document.title = d.text["seo.title"] || d.text["profile.name"]; setData(d); })
      .catch((e) => setError(e.message || "The portfolio couldn't be loaded."));
  };
  useEffect(() => { if (!data) load(); }, []);

  if (data) return <Site data={data} />;
  return (
    <div className="on-dark grid min-h-svh place-items-center bg-ink p-6 text-center text-paper">
      {error ? <div><p className="mb-4">{error}</p><button className="btn" onClick={load}>Try again</button></div> : <p>Loading…</p>}
    </div>
  );
}
