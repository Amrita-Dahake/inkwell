import {useEffect,useState} from "react";
import {useNavigate,Link} from "react-router-dom";
import {useAuth} from "../../context/AuthContext";
import {api} from "../../services/api";
import {statusLabel,formatDate} from "../../utils/format";
function Item({s,reload,onError}){
 const [note,setNote]=useState(""),[busy,setBusy]=useState(false);
 const review=async status=>{setBusy(true);try{await api("/admin/submissions/"+s.id+"/review",{method:"POST",body:{status,feedback:note}});setNote("");onError("");await reload()}catch(e){onError(e.message)}finally{setBusy(false)}};
 return <details className="project review"><summary><span><strong>{s.title}</strong><small>{s.author} · {formatDate(s.submitted_at)}</small></span><span className="pill">{statusLabel(s.status)}</span></summary><p className="manuscript">{s.content}</p>{s.next.length>0&&<label>Editorial feedback<textarea rows="4" value={note} onChange={e=>setNote(e.target.value)} placeholder="Explain your decision constructively."/></label>}
 <div className="actions">{s.next.map(n=><button disabled={busy} key={n} className="btn small" onClick={()=>review(n)}>{statusLabel(n)}</button>)}</div></details>
}
export default function AdminHome(){
 const {user,logout}=useAuth(),nav=useNavigate();const [items,setItems]=useState(null),[error,setError]=useState(""),[filter,setFilter]=useState("ALL"),[q,setQ]=useState(""),[last,setLast]=useState("");
 const load=()=>api("/admin/submissions").then(data=>{setItems(data);setLast(new Date().toLocaleTimeString());setError("")}).catch(e=>setError(e.message));
 useEffect(()=>{load();const t=setInterval(load,30000);return()=>clearInterval(t)},[]);
 const rows=items||[],pending=rows.filter(x=>x.status==="SUBMITTED").length;
 const filtered=rows.filter(x=>(filter==="ALL"||x.status===filter)&&((x.title+" "+x.author).toLowerCase().includes(q.toLowerCase())));
 return <div className="shell"><aside className="sidebar"><div className="brand">Inkwell / Editorial</div><nav><a className="active" href="#queue">Submission inbox ({pending})</a></nav><div className="sidebar-foot">{user.name}<br/><Link to="/change-password">Change password</Link><br/><button className="link" onClick={()=>{logout();nav("/")}}>Log out</button></div></aside><main className="main"><div className="row"><div><h1>Editorial inbox</h1><p className="fine">Refreshes every 30 seconds · {last?"Updated "+last:"Loading…"}</p></div><button className="btn ghost small" onClick={load}>Refresh</button></div>
 <div className="metrics"><article><strong>{pending}</strong><span>New submissions</span></article><article><strong>{rows.filter(x=>x.status==="UNDER_REVIEW").length}</strong><span>Under review</span></article><article><strong>{rows.length}</strong><span>All submissions</span></article></div>
 {error&&<p className="error" role="alert">{error}</p>}<div id="queue" className="filters"><label>Search manuscripts<input value={q} onChange={e=>setQ(e.target.value)} placeholder="Title or author"/></label><label>Filter by status<select value={filter} onChange={e=>setFilter(e.target.value)}>{["ALL",...new Set(rows.map(x=>x.status))].map(x=><option key={x} value={x}>{x==="ALL"?"All":statusLabel(x)}</option>)}</select></label></div>
 {items===null?<p>Loading…</p>:!filtered.length?<div className="empty">No matching submissions.</div>:filtered.map(s=><Item key={s.id} s={s} reload={load} onError={setError}/>)}</main></div>
}
