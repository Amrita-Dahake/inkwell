import {useEffect,useState} from "react";
import {api} from "../../services/api";
export default function Profile(){
 const [data,setData]=useState({bio:"",preferred_language:"English",genres:""}),[msg,setMsg]=useState(""),[ready,setReady]=useState(false);
 useEffect(()=>{api("/authors/me").then(d=>{setData(d);setReady(true)}).catch(e=>setMsg(e.message))},[]);
 const save=async e=>{e.preventDefault();try{setData(await api("/authors/me",{method:"PUT",body:data}));setMsg("Profile saved.")}catch(e){setMsg(e.message)}};
 return <><h1>Author profile</h1><p>Keep your biography and preferences ready for your publishing proposals.</p><form className="project create" onSubmit={save}><label>Author biography<textarea rows="7" maxLength={2000} value={data.bio||""} onChange={e=>setData({...data,bio:e.target.value})}/></label><label>Preferred language<input required maxLength={40} value={data.preferred_language||""} onChange={e=>setData({...data,preferred_language:e.target.value})}/></label><label>Genres<input maxLength={255} value={data.genres||""} onChange={e=>setData({...data,genres:e.target.value})}/></label><button disabled={!ready} className="btn">Save profile</button><p role="status">{msg}</p></form></>
}
