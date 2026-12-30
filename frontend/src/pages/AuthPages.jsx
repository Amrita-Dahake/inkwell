import {useEffect,useState} from "react";
import {Link,Navigate,useNavigate,useSearchParams} from "react-router-dom";
import {useAuth,homeFor} from "../context/AuthContext";
import {api} from "../services/api";
const loginPath=role=>role==="ADMIN"?"/admin-login":"/login";
const query=role=>"?role="+role;
function Shell({title,subtitle,children,footer}){
 return <div className="auth-wrap"><div className="auth-card account-card"><Link to="/" className="brand">Inkwell<span className="brand-dot">.</span></Link><h1>{title}</h1>{subtitle&&<p className="meta">{subtitle}</p>}{children}<div className="account-footer">{footer}</div></div></div>
}
function PortalTabs({role}){
 return <nav className="portal-tabs" aria-label="Choose portal"><Link className={role==="AUTHOR"?"active":""} to="/login">Author</Link><Link className={role==="ADMIN"?"active":""} to="/admin-login">Editorial</Link></nav>
}
function Password({label="Password",value,setValue,minLength=8,autoComplete="new-password"}){
 const [show,setShow]=useState(false);
 return <label>{label}<div className="password-row"><input type={show?"text":"password"} required minLength={minLength} maxLength={64} autoComplete={autoComplete} value={value} onChange={e=>setValue(e.target.value)}/><button className="link" type="button" onClick={()=>setShow(!show)}>{show?"Hide":"Show"}</button></div></label>
}
function useAction(){
 const [error,setError]=useState(""),[busy,setBusy]=useState(false);
 const run=async action=>{setError("");setBusy(true);try{await action()}catch(e){setError(e.message)}finally{setBusy(false)}};
 return {error,busy,run,setError};
}
export function Login({role="AUTHOR"}){
 const {user,loading,login,logout}=useAuth(),nav=useNavigate();
 const [email,setEmail]=useState(""),[password,setPassword]=useState("");
 const {error,busy,run}=useAction();
 useEffect(()=>{setPassword("")},[role]);
 if(loading)return <p className="center-note">Loading…</p>;
 if(user&&user.role===role)return <Navigate to={homeFor(user)} replace/>;
 return <Shell title={role==="ADMIN"?"Editorial login":"Author login"} subtitle={role==="ADMIN"?"Access your manuscript review workspace.":"Return to your writing workspace."} footer={<><p>New here? <Link to={role==="ADMIN"?"/editorial-register":"/register"}>Create {role==="ADMIN"?"editorial":"author"} account</Link></p><Link to={"/forgot-password"+query(role)}>Forgot password?</Link></>}>
 <PortalTabs role={role}/>
 {user&&<div className="guide">Signed in as {user.name} in the other portal. <button type="button" className="link" onClick={logout}>Sign out to switch</button></div>}
 <form onSubmit={e=>{e.preventDefault();run(async()=>nav(homeFor(await login(email,password,role)),{replace:true}))}}>
 <label>Email<input type="email" required autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)}/></label>
 <Password value={password} setValue={setPassword} minLength={1} autoComplete="current-password"/>
 {error&&<p role="alert" className="error">{error}</p>}
 <button className="btn account-submit" disabled={busy||!!user}>{busy?"Signing in…":"Log in"}</button>
 </form></Shell>
}
export function Register({role="AUTHOR"}){
 const {user,loading,register,editorialRegister,logout}=useAuth(),nav=useNavigate(),editor=role==="ADMIN";
 const [name,setName]=useState(""),[email,setEmail]=useState(""),[password,setPassword]=useState(""),[code,setCode]=useState("");
 const {error,busy,run,setError}=useAction();
 if(loading)return <p className="center-note">Loading…</p>;
 if(user&&user.role===role)return <Navigate to={homeFor(user)} replace/>;
 return <Shell title={editor?"Create editorial account":"Create author account"} subtitle={editor?"An owner invitation is required for editorial access.":"Start your manuscript and publishing journey."} footer={<><p>Already registered? <Link to={loginPath(role)}>Log in</Link></p><Link to={editor?"/register":"/editorial-register"}>{editor?"Create an author account instead":"Create an editorial account"}</Link></>}>
 {user&&<div className="guide">You are signed in to the other portal. <button className="link" onClick={logout}>Sign out</button> to create this account.</div>}
 <form onSubmit={e=>{e.preventDefault();if(new TextEncoder().encode(password).length>72){setError("Choose a password under 72 UTF-8 bytes.");return;}run(async()=>nav(homeFor(await (editor?editorialRegister(name,email,password,code):register(name,email,password))),{replace:true}))}}>
 <label>Your name<input required maxLength={120} autoComplete="name" value={name} onChange={e=>setName(e.target.value)}/></label>
 <label>Email<input type="email" required autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)}/></label>
 {editor&&<label>Editorial invitation code<input required type="password" autoComplete="off" value={code} onChange={e=>setCode(e.target.value)}/><small>Ask the Inkwell owner for a single-use code for an email not registered with Inkwell.</small></label>}
 <Password value={password} setValue={setPassword} minLength={editor?12:8}/>
 <p className="fine">Use at least {editor?12:8} characters.</p>
 {error&&<p className="error" role="alert">{error}</p>}
 <button className="btn account-submit" disabled={busy||!!user}>{busy?"Creating…":"Create account"}</button>
 </form></Shell>
}
function RoleField({role,setRole}){return <label>Account type<select value={role} onChange={e=>setRole(e.target.value)}><option value="AUTHOR">Author</option><option value="ADMIN">Editorial</option></select></label>}
export function ForgotPassword(){
 const [params]=useSearchParams(),[role,setRole]=useState(params.get("role")==="ADMIN"?"ADMIN":"AUTHOR"),[email,setEmail]=useState(""),[mode,setMode]=useState(null),[msg,setMsg]=useState("");
 const {error,busy,run}=useAction();
 useEffect(()=>{api("/auth/recovery-mode").then(setMode).catch(()=>setMode(null))},[]);
 return <Shell title="Forgot password?" subtitle="Choose the account you want to recover." footer={<Link to={loginPath(role)}>Back to login</Link>}>
 <form onSubmit={e=>{e.preventDefault();run(async()=>{setMsg((await api("/auth/forgot-password",{method:"POST",body:{email,role}})).message)})}}>
 <RoleField role={role} setRole={setRole}/><label>Email<input type="email" required value={email} onChange={e=>setEmail(e.target.value)}/></label>
 {mode?.email_enabled===false&&<div className="guide">Email recovery is not configured in this local installation. The owner can generate a code privately using <code>py run.py reset</code> in a second CMD.</div>}
 {error&&<p className="error" role="alert">{error}</p>}{msg&&<p role="status">{msg}</p>}
 {mode?.email_enabled&&<button className="btn account-submit" disabled={busy}>{busy?"Requesting…":"Send recovery code"}</button>}
 </form><Link className="btn ghost account-submit" to={"/reset-password"+query(role)+"&email="+encodeURIComponent(email)}>I have a recovery code</Link>
 </Shell>
}
export function ResetPassword(){
 const [params]=useSearchParams(),nav=useNavigate(),{logout}=useAuth();
 const [role,setRole]=useState(params.get("role")==="ADMIN"?"ADMIN":"AUTHOR"),[email,setEmail]=useState(params.get("email")||""),[code,setCode]=useState(""),[password,setPassword]=useState(""),[confirm,setConfirm]=useState("");
 const {error,busy,run,setError}=useAction();
 return <Shell title="Reset password" subtitle="Enter the single-use code for your account." footer={<Link to={"/forgot-password"+query(role)}>Request a new code</Link>}>
 <form onSubmit={e=>{e.preventDefault();if(password!==confirm){setError("Passwords do not match.");return;}run(async()=>{await api("/auth/reset-password",{method:"POST",body:{email,role,code,password}});logout();nav(loginPath(role),{replace:true,state:{reset:true}})})}}>
 <RoleField role={role} setRole={setRole}/><label>Email<input required type="email" value={email} onChange={e=>setEmail(e.target.value)}/></label><label>Recovery code<input required autoComplete="off" value={code} onChange={e=>setCode(e.target.value)}/></label>
 <Password label="New password" value={password} setValue={setPassword} minLength={role==="ADMIN"?12:8}/><Password label="Confirm password" value={confirm} setValue={setConfirm} minLength={role==="ADMIN"?12:8}/>
 {error&&<p className="error" role="alert">{error}</p>}<button className="btn account-submit" disabled={busy}>{busy?"Resetting…":"Reset password"}</button></form></Shell>
}
export function ChangePassword(){
 const {user,loading,logout}=useAuth(),nav=useNavigate(),[current,setCurrent]=useState(""),[password,setPassword]=useState(""),[confirm,setConfirm]=useState("");
 const {error,busy,run,setError}=useAction();
 if(loading)return <p>Loading…</p>;
 if(!user)return <Navigate to="/login" replace/>;
 return <Shell title="Change password" subtitle="Changing your password signs you out of all sessions." footer={<Link to={homeFor(user)}>Back to workspace</Link>}>
 <form onSubmit={e=>{e.preventDefault();if(password!==confirm){setError("Passwords do not match.");return;}run(async()=>{await api("/auth/change-password",{method:"POST",body:{current_password:current,password}});const role=user.role;logout();nav(loginPath(role),{replace:true})})}}>
 <Password label="Current password" value={current} setValue={setCurrent} minLength={1} autoComplete="current-password"/><Password label="New password" value={password} setValue={setPassword} minLength={user.role==="ADMIN"?12:8}/><Password label="Confirm password" value={confirm} setValue={setConfirm} minLength={user.role==="ADMIN"?12:8}/>
 {error&&<p className="error" role="alert">{error}</p>}<button className="btn account-submit" disabled={busy}>{busy?"Updating…":"Change password"}</button></form></Shell>
}
