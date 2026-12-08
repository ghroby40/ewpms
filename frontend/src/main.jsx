import React,{useEffect,useState} from "react";
import{createRoot}from"react-dom/client";
import{api}from"./api";
import"./style.css";
function App(){
 const[user,setUser]=useState(null),[email,setEmail]=useState(""),[password,setPassword]=useState(""),[error,setError]=useState("");
 async function load(){try{setUser(await api("/api/auth/me"))}catch{try{const r=await api("/api/auth/refresh",{method:"POST"});setUser(r.user)}catch{setUser(null)}}}
 useEffect(()=>{load()},[]);
 async function login(e){e.preventDefault();setError("");try{const r=await api("/api/auth/login",{method:"POST",body:JSON.stringify({email,password})});setUser(r.user);setPassword("")}catch(x){setError(x.message)}}
 async function logout(){try{await api("/api/auth/logout",{method:"POST"})}finally{setUser(null)}}
 return <main><section className="panel"><h1>منظومة إدارة مشروعات المياه والصرف الصحي</h1>{user?<><h2>مرحباً، {user.full_name}</h2><p>الدور الوظيفي: {user.role}</p><button onClick={logout}>تسجيل الخروج</button></>:<form onSubmit={login}><label>البريد الإلكتروني<input type="email" required value={email} onChange={e=>setEmail(e.target.value)}/></label><label>كلمة المرور<input type="password" required value={password} onChange={e=>setPassword(e.target.value)}/></label>{error&&<p className="error">{error}</p>}<button>تسجيل الدخول</button></form>}</section></main>
}
createRoot(document.getElementById("root")).render(<App/>);
