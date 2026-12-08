const API = import.meta.env.VITE_API_URL || "";
export async function api(path, options={}) {
  const csrf = document.cookie.split("; ").find(x=>x.startsWith("ewpms_csrf="))?.split("=")[1];
  const response = await fetch(API+path,{credentials:"include",...options,
    headers:{"Content-Type":"application/json",...(csrf?{"X-CSRF-Token":decodeURIComponent(csrf)}:{}),...options.headers}});
  if(!response.ok) throw new Error((await response.json().catch(()=>({}))).detail || "Request failed");
  if(response.status===204) return null;
  return response.json();
}
