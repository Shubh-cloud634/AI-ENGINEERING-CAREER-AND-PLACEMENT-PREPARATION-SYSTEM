import {useEffect,useRef,useState} from 'react';
import InterviewMonitor from './InterviewMonitor';

const isAndroidApp=typeof navigator!=='undefined'&&navigator.userAgent.includes('PlacementStudioAndroid');
// Must be invoked directly inside the user's Start/Resume click, before network awaits.
let fullscreenRequest:Promise<string>|null=null;
export function requestPracticeFullscreen():Promise<string>{
 if(isAndroidApp)return Promise.resolve('');
 if(fullscreenRequest)return fullscreenRequest;
 if(document.fullscreenElement)return Promise.resolve('');
 if(!document.documentElement.requestFullscreen)return Promise.resolve('Fullscreen is unavailable here. Open this app in a supported browser.');
 fullscreenRequest=document.documentElement.requestFullscreen().then(()=>'').catch(()=>'Fullscreen was blocked. Use Enter fullscreen to retry; Escape remains available.').finally(()=>{fullscreenRequest=null});
 return fullscreenRequest;
}
export default function PracticeEnvironment({active,deadline,onExpire}:{active:boolean;deadline?:number;onExpire?:()=>void}){
 const [remaining,setRemaining]=useState(0),[events,setEvents]=useState<string[]>([]),[away,setAway]=useState(false),[error,setError]=useState(''),[full,setFull]=useState(!!document.fullscreenElement);
 const wasAway=useRef(false),expire=useRef(onExpire);expire.current=onExpire;
 useEffect(()=>{
  if(!active)return;
  setEvents([]);wasAway.current=false;setAway(false);setFull(!!document.fullscreenElement);
  const log=(s:string)=>setEvents(v=>[...v,`${new Date().toLocaleTimeString()}: ${s}`].slice(-100));
  const leave=()=>{if(!wasAway.current){wasAway.current=true;setAway(true);log('Window/tab out of focus')}};
  const back=()=>{if(wasAway.current&&document.visibilityState!=='hidden'){wasAway.current=false;setAway(false);log('Returned to practice')}};
  const visibility=()=>document.visibilityState==='hidden'?leave():back();
  const fullscreen=()=>{setFull(!!document.fullscreenElement);log(document.fullscreenElement?'Fullscreen entered':'Fullscreen exited')};
  window.addEventListener('blur',leave);window.addEventListener('focus',back);document.addEventListener('visibilitychange',visibility);document.addEventListener('fullscreenchange',fullscreen);
  return()=>{window.removeEventListener('blur',leave);window.removeEventListener('focus',back);document.removeEventListener('visibilitychange',visibility);document.removeEventListener('fullscreenchange',fullscreen);if(document.fullscreenElement)void document.exitFullscreen().catch(()=>{})};
 },[active]);
 useEffect(()=>{if(!deadline)return;let notified=false;const tick=()=>{const left=Math.max(0,Math.ceil((deadline-Date.now())/1000));setRemaining(left);if(!left&&!notified){notified=true;expire.current?.()}};tick();const timer=setInterval(tick,250);return()=>clearInterval(timer)},[deadline]);
 return <><section className="card"><div className="section-heading"><h3>{active?'Practice session active':'Practice setup'}</h3>{!!deadline&&<strong role="timer" aria-label="Time remaining">{Math.floor(remaining/60)}:{String(remaining%60).padStart(2,'0')}</strong>}{!isAndroidApp&&<button className="secondary" onClick={()=>void requestPracticeFullscreen().then(setError)} disabled={full}>Enter fullscreen</button>}</div>{error&&<p role="alert">{error}</p>}{active&&away&&<p role="status">Return to the practice window when ready.</p>}<p className="footnote">Camera and microphone start with your session, subject to browser permission. Preview and recordings stay on this device. Focus changes are self-review events, not cheating scores.{!isAndroidApp&&' Escape exits fullscreen.'}</p><details><summary>Focus activity ({events.length})</summary>{events.map((e,i)=><p key={i}>{e}</p>)}</details></section><InterviewMonitor active={active}/></>;
}
