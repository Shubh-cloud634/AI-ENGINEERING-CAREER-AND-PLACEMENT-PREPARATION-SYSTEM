export type User={id:number;name:string;email:string;role:string;profile:{target_role?:string;college?:string;cgpa?:number;skills?:string[]}};
let csrf='';
export const setCsrf=(token:string)=>{csrf=token};

// In production, VITE_API_BASE is set to the Render backend URL.
// In local dev, the Vite proxy forwards /api → http://127.0.0.1:8000.
const API_ROOT: string = (import.meta.env.VITE_API_BASE as string) || '';

export async function api<T=any>(path:string,method='GET',body?:unknown):Promise<T>{
 const isFile=body instanceof FormData;
 const requestCsrf=csrf;
 const response=await fetch(API_ROOT+'/api'+path,{method,credentials:'include',headers:{...(isFile?{}:{'Content-Type':'application/json'}),...(method==='GET'?{}:{'X-CSRF-Token':csrf})},body:body===undefined?undefined:isFile?body:JSON.stringify(body)});
 const data=await response.json().catch(()=>({detail:'The server returned an unreadable response.'}));
 if(response.status===401 && requestCsrf && requestCsrf===csrf && !['/auth/login','/auth/register'].includes(path)){setCsrf('');window.dispatchEvent(new Event('placement:session-expired'));}
 if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:Array.isArray(data.detail)?data.detail.map((x:any)=>x.msg).join('; '):'Request failed.');
 return data;
}
