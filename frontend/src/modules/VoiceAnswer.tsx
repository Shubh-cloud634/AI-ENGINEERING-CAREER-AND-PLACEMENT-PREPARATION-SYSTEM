import {useEffect,useRef,useState} from 'react';

type Recognition = {lang:string;continuous:boolean;interimResults:boolean;onresult:((e:any)=>void)|null;onerror:((e:any)=>void)|null;onend:(()=>void)|null;start:()=>void;stop:()=>void;abort:()=>void};
function recognizer(): (new()=>Recognition)|undefined {const w=window as any;return w.SpeechRecognition||w.webkitSpeechRecognition}

export default function VoiceAnswer({question,turnKey,enabled,disabled,onText,onListening,language}:{question:string;turnKey:string;enabled:boolean;disabled:boolean;onText:(text:string)=>void;onListening:(value:boolean)=>void;language:string}){
 const [phase,setPhase]=useState('Ready'),[error,setError]=useState(''),[interim,setInterim]=useState('');
 const recognition=useRef<Recognition|null>(null),version=useRef(0),timer=useRef<ReturnType<typeof setTimeout>|undefined>(undefined),callbacks=useRef({onText,onListening});callbacks.current={onText,onListening};
 function stop(){version.current++;if(timer.current)clearTimeout(timer.current);const r=recognition.current;recognition.current=null;if(r){r.onend=null;r.onresult=null;r.onerror=null;r.abort()}window.speechSynthesis?.cancel();callbacks.current.onListening(false);setInterim('');setPhase('Ready')}
 function listen(){
  stop();setError('');const Constructor=recognizer();if(!Constructor){setError('Voice recognition is unavailable in this browser. Use Chrome/Edge where supported, or type your answer.');return}
  const current=version.current;const r=new Constructor();recognition.current=r;r.lang=language;r.continuous=true;r.interimResults=true;
  r.onresult=(e:any)=>{if(current!==version.current)return;let pending='';for(let i=e.resultIndex;i<e.results.length;i++){const text=e.results[i][0].transcript;if(e.results[i].isFinal)callbacks.current.onText(text);else pending+=text}setInterim(pending)};
  r.onerror=(e:any)=>{if(current!==version.current)return;setError(`Speech recognition stopped (${e.error}). Check microphone permission/network, retry, or type your answer.`);setPhase('Ready');callbacks.current.onListening(false)};
  r.onend=()=>{if(current!==version.current)return;if(timer.current)clearTimeout(timer.current);recognition.current=null;callbacks.current.onListening(false);setInterim('');setPhase('Review transcript')};
  try{r.start();setPhase('Listening');callbacks.current.onListening(true);timer.current=setTimeout(()=>r.stop(),120000)}catch{stop();setError('Could not start speech recognition. Retry or type your answer.')}
 }
 function speak(){
  stop();setError('');if(!window.speechSynthesis){setError('Read-aloud is unavailable. Read the displayed question and use Start listening.');return}
  const current=version.current;const utterance=new SpeechSynthesisUtterance(question);utterance.lang=language;setPhase('Interviewer speaking');
  utterance.onend=()=>{if(current===version.current)listen()};utterance.onerror=()=>{if(current===version.current){setPhase('Ready');setError('Read-aloud was interrupted. Use Start listening when ready.')}};
  window.speechSynthesis.speak(utterance);
 }
 useEffect(()=>{if(enabled&&!disabled&&question)speak();else stop();return stop},[turnKey,enabled,language,disabled]);
 return <section className="notice" style={{display:'block'}}><strong>Voice interview · {phase}</strong><p className="footnote">Browser speech services may send audio/text to their provider and may need internet. Qwen processes the submitted transcript locally. Camera/mic preview mute does not mute speech recognition. Use Stop listening here. Review the transcript before sending; silence does not auto-submit.</p>{error&&<p role="alert">{error}</p>}{interim&&<p aria-live="polite">Hearing: {interim}</p>}<div className="device-controls"><button type="button" className="secondary" disabled={!enabled||disabled} onClick={speak}>Replay question</button><button type="button" className="secondary" disabled={!enabled||disabled||phase==='Listening'} onClick={listen}>Start listening</button><button type="button" className="secondary" onClick={()=>{if(recognition.current){recognition.current.stop();setPhase('Finishing transcript')}else stop()}}>Stop listening</button></div></section>;
}
