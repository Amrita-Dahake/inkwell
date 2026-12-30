import {useEffect,useState} from "react";
import {useSearchParams} from "react-router-dom";
import {api} from "../../services/api";
const stages=["PLANNED","SENT","AWAITING_REPLY","ACCEPTED","REJECTED","WITHDRAWN"];
const fresh=(publisher="")=>({publisher,title:"",status:"PLANNED",sent_date:"",followup_date:"",notes:""});
export default function Tracker(){
 const [params]=useSearchParams(); const [form,setForm]=useState(fresh(params.get("publisher")||"")), [items,setItems]=useState([]),[error,setError]=useState(""),[busy,setBusy]=useState(false);
 const load=()=>api("/tracker").then(setItems).catch(e=>setError(e.message));
 useEffect(()=>{load()},[]);
 const change=(k,v)=>setForm(f=>({...f,[k]:v}));
 const save=async e=>{e.preventDefault();setBusy(true);setError("");try{await api("/tracker"+(form.id?"/"+form.id:""),{method:form.id?"PUT":"POST",body:{...form,sent_date:form.sent_date||null,followup_date:form.followup_date||null}});setForm(fresh());await load()}catch(e){setError(e.message)}finally{setBusy(false)}};
 const remove=async id=>{if(!confirm("Remove this tracking record?"))return;try{await api("/tracker/"+id,{method:"DELETE"});await load()}catch(e){setError(e.message)}};
 const now=new Date();const today=[now.getFullYear(),String(now.getMonth()+1).padStart(2,"0"),String(now.getDate()).padStart(2,"0")].join("-");
 return <><h1>Submission journal</h1><p className="lede small-lede">Keep track of manuscripts you send outside Inkwell. Nothing is sent automatically.</p>
 <div className="metrics"><article><strong>{items.length}</strong><span>Tracked</span></article><article><strong>{items.filter(x=>["SENT","AWAITING_REPLY"].includes(x.status)).length}</strong><span>Awaiting news</span></article><article><strong>{items.filter(x=>x.followup_date&&x.followup_date<=today&&["SENT","AWAITING_REPLY"].includes(x.status)).length}</strong><span>Follow-up due</span></article></div>
 {error&&<p className="error" role="alert">{error}</p>}
 <form className="project" onSubmit={save}><h2>{form.id?"Edit entry":"Track a submission"}</h2><div className="grid"><label>Publisher or agency<input required value={form.publisher} onChange={e=>change("publisher",e.target.value)}/></label><label>Manuscript title<input required value={form.title} onChange={e=>change("title",e.target.value)}/></label><label>Status<select value={form.status} onChange={e=>change("status",e.target.value)}>{stages.map(s=><option key={s}>{s}</option>)}</select></label><label>Submitted on<input type="date" value={form.sent_date||""} onChange={e=>change("sent_date",e.target.value)}/></label><label>Follow-up date<input type="date" value={form.followup_date||""} onChange={e=>change("followup_date",e.target.value)}/></label></div><label>Notes<textarea rows="2" value={form.notes} onChange={e=>change("notes",e.target.value)}/></label><button disabled={busy} className="btn">{busy?"Saving…":"Save entry"}</button>{form.id&&<button className="btn ghost" type="button" onClick={()=>setForm(fresh())}>Cancel</button>}</form>
 <h2 className="row">Your submissions</h2>{!items.length&&<p className="fine">No external submissions yet.</p>}
 <div className="grid">{items.map(x=><article className="project" key={x.id}><header><h3>{x.publisher}</h3><span className="pill">{x.status.replaceAll("_"," ")}</span></header><p>{x.title}</p><p className="meta">Sent: {x.sent_date||"Not yet"} · Follow-up: {x.followup_date||"Not set"}</p>{x.followup_date&&x.followup_date<=today&&["SENT","AWAITING_REPLY"].includes(x.status)&&<p className="due">Follow-up due</p>}<p className="manuscript">{x.notes}</p><div className="actions"><button className="btn small" onClick={()=>{setForm(x);window.scrollTo(0,0)}}>Edit</button><button className="btn ghost small" onClick={()=>remove(x.id)}>Remove</button></div></article>)}</div></>
}
