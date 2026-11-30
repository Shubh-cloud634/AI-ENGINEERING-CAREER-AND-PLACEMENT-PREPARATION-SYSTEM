import {useEffect,useState} from 'react';
export function useLoad<T>(loader:()=>Promise<T>,deps:unknown[]=[]){
 const [data,setData]=useState<T>();const [error,setError]=useState('');const [loading,setLoading]=useState(true);const [version,setVersion]=useState(0);
 useEffect(()=>{let active=true;setLoading(true);setError('');loader().then(value=>{if(active)setData(value)}).catch(e=>{if(active)setError(e.message)}).finally(()=>{if(active)setLoading(false)});return()=>{active=false}},[...deps,version]);
 return {data,error,loading,reload:()=>setVersion(v=>v+1)};
}
export function ErrorNote({error}:{error?:string}){return error?<div className="notice error" role="alert">{error}</div>:null}
export function Loading(){return <div className="empty" role="status">Loading your workspace…</div>}
export function Empty({children}:{children:React.ReactNode}){return <div className="empty">{children}</div>}
export function PageTitle({eyebrow,title,description,children}:{eyebrow:string;title:string;description:string;children?:React.ReactNode}){return <div className="page-title"><div><span className="eyebrow">{eyebrow}</span><h1>{title}</h1><p>{description}</p></div>{children}</div>}
export function Meter({value}:{value:number}){return <div className="meter"><span style={{width:`${Math.max(0,Math.min(100,value))}%`}}/></div>}
