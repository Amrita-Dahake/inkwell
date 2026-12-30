import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../services/api.js";
import { useAuth } from "../../context/AuthContext.jsx";
import { typeLabel, statusLabel, formatDate, STAGES } from "../../utils/format.js";

function ProjectCard({ p }) {
  // Progress is the stage in the publishing journey, not an estimate of how much is written.
  const stage = Math.max(0, STAGES.indexOf(p.status));
  const pct = Math.round((stage / (STAGES.length - 1)) * 100);
  return (
    <article className="project">
      <header>
        <h3>{p.title}</h3>
        <span className={`pill ${p.status.toLowerCase()}`}>{statusLabel(p.status)}</span>
      </header>
      <p className="meta">{typeLabel(p.work_type)} · {p.word_count.toLocaleString()} words · Updated {formatDate(p.updated_at)}</p>
      <div className="progress" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label="Progress toward publication">
        <span style={{ width: `${pct}%` }} />
      </div>
      <p className="fine">Journey: {statusLabel(p.status)}, step {stage + 1} of {STAGES.length}</p>
      <div className="actions">
        <Link className="btn small" to={`/app/project/${p.project_id}`}>Continue writing</Link>
      </div>
    </article>
  );
}

export default function Dashboard() {
  const { user } = useAuth();
  const [projects, setProjects] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/projects").then(setProjects).catch((e) => setError(e.message));
  }, []);

  return (
    <>
      <h1>Welcome, {user.name}</h1>
      <div className="metrics"><article><strong>{projects?.length??"–"}</strong><span>Writing projects</span></article><article><strong>{projects?.reduce((s,p)=>s+p.word_count,0).toLocaleString()??"–"}</strong><span>Total words</span></article><article><strong>{projects?.filter(p=>p.status!=="DRAFT").length??"–"}</strong><span>Beyond draft</span></article></div>
      <div className="row">
        <h2>My projects</h2>
        <Link className="btn small" to="/app/new">New project</Link>
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      {projects === null && !error && <p>Loading…</p>}
      {projects?.length === 0 && (
        <div className="empty">
          <p>Nothing here yet. Choose what you are writing, and give it a working title.</p>
          <Link className="btn" to="/app/new">Start your first project</Link>
        </div>
      )}
      <div className="grid">{projects?.map((p) => <ProjectCard key={p.project_id} p={p} />)}</div>
    </>
  );
}
