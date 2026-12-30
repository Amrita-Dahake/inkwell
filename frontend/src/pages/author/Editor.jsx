import { useEffect, useRef, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { api } from "../../services/api.js";
import { statusLabel } from "../../utils/format.js";

export default function Editor() {
  const { id } = useParams();
  const [p, setP] = useState(null);
  const [text, setText] = useState("");
  const [notes, setNotes] = useState([]);
  const [msg, setMsg] = useState("");
  const [ai, setAi] = useState(null);
  const [busy, setBusy] = useState(false);
  const [versions,setVersions]=useState(null);
  const saved = useRef("");
  const current = useRef("");
  const queue = useRef(Promise.resolve());
  current.current = text;

  // Saves run one at a time, so an older save can never land after a newer one.
  const save = (newVersion = false) => {
    const job = queue.current.then(async () => {
      const content = current.current;
      if (!newVersion && content === saved.current) return;
      const r = await api(`/projects/${id}/content`, { method: "PUT", body: { content, new_version: newVersion } });
      saved.current = content;
      setMsg(`Saved, version ${r.version_number}`);
    });
    queue.current = job.catch((e) => setMsg(e.message));
    return job;
  };

  useEffect(() => {
    api(`/projects/${id}`).then((d) => { saved.current = d.content; setText(d.content); setP(d); }).catch((e) => setMsg(e.message));
    api(`/projects/${id}/feedback`).then(setNotes).catch(() => {});
    const warn = (e) => { if (current.current !== saved.current) e.preventDefault(); };
    window.addEventListener("beforeunload", warn);
    return () => { window.removeEventListener("beforeunload", warn); save().catch(() => {}); };
  }, [id]);

  useEffect(() => {
    if (!p || text === saved.current) return;
    setMsg("Unsaved changes");
    const t = setTimeout(() => save().catch(() => {}), 1500);
    return () => clearTimeout(t);
  }, [text]);

  const submit = async () => {
    if (!window.confirm("Submit this version for review? It will be locked.")) return;
    try {
      await save();
      const r = await api(`/projects/${id}/submit`, { method: "POST" });
      setP({ ...p, status: r.status });
      setMsg("Submitted");
    } catch (e) { setMsg(e.message); }
  };

  const askMentor = async (cloud = false) => {
    setBusy(true);
    try {
      await save();
      setAi(await api(`/projects/${id}/mentor?cloud=${cloud}`, { method: "POST" }));
    } catch (e) { setMsg(e.message); }
    setBusy(false);
  };

  const download = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type: "text/plain" }));
    a.download = `${p.title}.txt`;
    a.click();
    URL.revokeObjectURL(a.href);
  };

  if (!p) return <p>{msg || "Loading…"}</p>;
  const canSubmit = ["DRAFT", "REVISION_REQUIRED", "REJECTED"].includes(p.status);
  return (
    <>
      <Link to="/app">← Dashboard</Link>
      <h1>{p.title}</h1>
      <p className="meta">{statusLabel(p.status)} · {text.split(/\s+/).filter(Boolean).length} words · <span role="status">{msg}</span></p>
      <div className="workspace">
      <div>
      <textarea className="editor" aria-label="Manuscript" value={text} onChange={(e) => setText(e.target.value)} />
      <div className="actions">
        <button className="btn small" onClick={() => save(true).catch(() => {})}>Save as new version</button>
        <button className="btn ghost small" onClick={async()=>{try{await save();setVersions(await api(`/projects/${id}/versions`))}catch(e){setMsg(e.message)}}}>Version history</button>
        <button className="btn ghost small" onClick={download}>Download .txt</button>
        <button className="btn ghost small" onClick={submit} disabled={!canSubmit}>Submit to Inkwell Press</button>
      </div>
      </div>
      <aside className="project">
        <h2>AI mentor</h2>
        <p className="fine">Free local review uses writing rules and statistics, not generative AI. Cloud review is optional and sends up to 30,000 characters to Anthropic.</p>
        <button className="btn small" onClick={()=>askMentor(false)} disabled={busy}>{busy ? "Reading…" : "Review my writing"}</button>
        <button className="btn ghost small" disabled={busy} onClick={()=>{if(confirm("Send this manuscript extract to Anthropic for AI feedback?"))askMentor(true)}}>Optional cloud mentor</button>
        {ai && <>
          <p>{ai.stats.words_per_sentence} words per sentence · {ai.stats.variety_percent}% unique words</p>
          {ai.stats.repeated.length > 0 && <p>Repeated: {ai.stats.repeated.join(", ")}</p>}
          <p className="manuscript">{ai.advice}</p>
        </>}
      </aside>
      </div>
      {versions&&<section className="project"><div className="row"><h2>Version history</h2><button className="link" onClick={()=>setVersions(null)}>Close</button></div>{versions.map(v=><details key={v.version}><summary>Version {v.version} · {v.words} words {v.locked?"· Submitted snapshot":""}</summary><p className="manuscript">{v.content}</p></details>)}</section>}
      {notes.length > 0 && <><h2>Editor feedback</h2>{notes.map((n) => <p key={n.id} className="guide">{n.text}</p>)}</>}
    </>
  );
}
