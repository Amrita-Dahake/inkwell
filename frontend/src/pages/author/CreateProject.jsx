import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../../services/api.js";
import { WORK_TYPES } from "../../utils/format.js";

export default function CreateProject() {
  const nav = useNavigate();
  const [type, setType] = useState("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [guide, setGuide] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!type) return setGuide(null);
    setGuide(null);
    api(`/formatting-profiles/${type}`).then(setGuide).catch((e) => setError(e.message));
  }, [type]);

  const submit = async (e) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      await api("/projects", { method: "POST", body: { title, work_type: type, description: description || null } });
      nav("/app");
    } catch (err) { setError(err.message); setBusy(false); }
  };

  return (
    <form onSubmit={submit} className="create">
      <h1>What are you writing?</h1>
      <div className="types" role="radiogroup" aria-label="Type of work">
        {WORK_TYPES.map(([value, label]) => (
          <button type="button" key={value} role="radio" aria-checked={type === value}
            className={`type ${type === value ? "on" : ""}`} onClick={() => setType(value)}>{label}</button>
        ))}
      </div>

      {guide && (
        <section className="guide">
          <h2>How we suggest laying this out</h2>
          <p className="fine">Starting points, not rules. You can change any of them later.</p>
          <p className="specs">{guide.page_size} page · {guide.margin_mm} mm margins · {guide.font_family} {guide.font_size_pt} pt · line spacing {guide.line_spacing}</p>
          <dl>
            {guide.guidance.map((g) => (
              <div key={g.topic}><dt>{g.topic}: {g.recommendation}</dt><dd>Why: {g.why}</dd></div>
            ))}
          </dl>
        </section>
      )}

      {type && (
        <>
          <label>Working title<input value={title} onChange={(e) => setTitle(e.target.value)} required maxLength={255} /></label>
          <label>What is it about? (optional)<textarea rows={3} value={description} onChange={(e) => setDescription(e.target.value)} maxLength={2000} /></label>
          {error && <p className="error" role="alert">{error}</p>}
          <button className="btn" disabled={busy || !title.trim()}>{busy ? "Creating…" : "Create project"}</button>
        </>
      )}
    </form>
  );
}
