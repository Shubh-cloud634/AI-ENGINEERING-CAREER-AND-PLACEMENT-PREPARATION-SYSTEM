import React from 'react';
import {afterEach,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,cleanup,act,waitFor} from '@testing-library/react';
import VoiceAnswer from '../src/modules/VoiceAnswer';
import Coding from '../src/modules/Coding';
import Interviews from '../src/modules/Interviews';
import {api} from '../src/api';
vi.mock('../src/api',()=>({api:vi.fn()}));
vi.mock('../src/modules/InterviewMonitor',()=>({default:({active}:any)=><div>Devices {active?'requested':'stopped'}</div>}));
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.restoreAllMocks();vi.clearAllMocks();sessionStorage.clear()});
function speech(){
 const instances:any[]=[];const utterances:any[]=[];
 class Recognition{lang='';continuous=false;interimResults=false;onresult:any;onend:any;onerror:any;start=vi.fn();abort=vi.fn();stop=vi.fn(()=>this.onend?.());constructor(){instances.push(this)}}
 vi.stubGlobal('SpeechRecognition',Recognition);vi.stubGlobal('SpeechSynthesisUtterance',class{lang='';onend:any;onerror:any;constructor(public text:string){utterances.push(this)}});
 vi.stubGlobal('speechSynthesis',{cancel:vi.fn(),speak:vi.fn()});return {instances,utterances};
}
it('speaks before listening, captures final text once and releases recognition on unmount',()=>{
 const {instances,utterances}=speech();const text=vi.fn(),listening=vi.fn();
 const view=render(<VoiceAnswer question="Explain arrays" turnKey="1:0" enabled disabled={false} language="en-IN" onText={text} onListening={listening}/>);
 expect(utterances[0].text).toBe('Explain arrays');expect(instances).toHaveLength(0);
 act(()=>utterances[0].onend());expect(instances[0].start).toHaveBeenCalledOnce();expect(listening).toHaveBeenLastCalledWith(true);
 act(()=>instances[0].onresult({resultIndex:0,results:[Object.assign([{transcript:'Arrays store elements'}],{isFinal:true})]}));expect(text).toHaveBeenCalledExactlyOnceWith('Arrays store elements');
 const late=instances[0].onresult;view.unmount();expect(instances[0].abort).toHaveBeenCalled();act(()=>late({resultIndex:0,results:[]}));expect(text).toHaveBeenCalledTimes(1);
});
it('stops speaking without unexpectedly opening the microphone and supports missing speech API',()=>{
 const {utterances,instances}=speech();render(<VoiceAnswer question="A question" turnKey="1" enabled disabled={false} language="hi-IN" onText={vi.fn()} onListening={vi.fn()}/>);
 fireEvent.click(screen.getByRole('button',{name:'Stop listening'}));act(()=>utterances[0].onend());expect(instances).toHaveLength(0);
 vi.stubGlobal('SpeechRecognition',undefined);fireEvent.click(screen.getByRole('button',{name:'Start listening'}));expect(screen.getByRole('alert').textContent).toContain('unavailable');
});
it('restores an expired coding deadline without allowing a run and keeps the code',async()=>{
 const p={id:'count-threshold-2',title:'Threshold count',topic:'Arrays',difficulty:'Easy',time_limit_seconds:720,signature:'def solve(data): pass',description:'Count entries',examples:[]};
 vi.mocked(api).mockImplementation(async path=>path==='/coding'?[p]:{id:10,problem:p,problem_id:p.id,deadline:1,server_now:2});
 sessionStorage.setItem('coding-draft-10','def solve(data): return 42');render(<Coding/>);
 await screen.findByText(/Time is up/);expect((screen.getByRole('button',{name:'Run tests'}) as HTMLButtonElement).disabled).toBe(true);expect((screen.getByLabelText('Python 3 solution') as HTMLTextAreaElement).value).toContain('return 42');
});
it('starts one random coding attempt and requests fullscreen before the API resolves',async()=>{
 const p={id:'a',title:'Array task',topic:'Arrays',difficulty:'Easy',time_limit_seconds:720,signature:'def solve(data): pass',description:'Task',examples:[]};let resolve!:(a:any)=>void;
 const fullscreen=vi.fn().mockResolvedValue(undefined);Object.defineProperty(document.documentElement,'requestFullscreen',{configurable:true,value:fullscreen});
 vi.mocked(api).mockImplementation(path=>path==='/coding'?Promise.resolve([p]):path==='/coding/attempt/active'?Promise.resolve(null):new Promise(r=>{resolve=r}));
 render(<Coding/>);const button=await screen.findByRole('button',{name:'Start random challenge'});fireEvent.click(button);fireEvent.click(button);expect(fullscreen).toHaveBeenCalledOnce();
 await waitFor(()=>expect(vi.mocked(api).mock.calls.filter(c=>c[0]==='/coding/start')).toHaveLength(1));
 await act(async()=>resolve({id:20,problem:p,problem_id:'a',deadline:1000,server_now:280}));expect(screen.getByText('Array task')).toBeTruthy();expect(screen.getByText('Devices requested')).toBeTruthy();
});
it('interview start speaks the received question and sends a reviewed spoken transcript',async()=>{
 const {instances,utterances}=speech();Object.defineProperty(document.documentElement,'requestFullscreen',{configurable:true,value:vi.fn().mockResolvedValue(undefined)});
 const session={id:55,role:'Developer',interview_type:'Technical',rounds:1,status:'active',messages:[{role:'assistant',content:'Explain a database index.'}],evaluations:[]};
 vi.mocked(api).mockImplementation(async(path,method,body)=>{
  if(path==='/interviews/status')return {ready:true,model:'qwen'};
  if(path==='/interviews/start')return session;
  if(path==='/interviews/55/answer')return {...session,status:'completed',evaluations:[{correctness:3,clarity:3,depth:3,feedback:'Good start'}]};
  return [];
 });
 render(<Interviews/>);const start=await screen.findByRole('button',{name:'Start AI interview'});await waitFor(()=>expect((start as HTMLButtonElement).disabled).toBe(false));fireEvent.click(start);
 await screen.findByText('Explain a database index.');await waitFor(()=>expect(utterances).toHaveLength(1));act(()=>utterances[0].onend());
 act(()=>instances[0].onresult({resultIndex:0,results:[Object.assign([{transcript:'An index speeds up lookups.'}],{isFinal:true})]}));expect((screen.getByRole('button',{name:'Send answer for feedback'}) as HTMLButtonElement).disabled).toBe(true);
 fireEvent.click(screen.getByRole('button',{name:'Stop listening'}));fireEvent.click(screen.getByRole('button',{name:'Send answer for feedback'}));
 await screen.findByText(/Session complete/);expect(api).toHaveBeenCalledWith('/interviews/55/answer','POST',{answer:'An index speeds up lookups.',turn:0});expect(screen.getByText('Devices stopped')).toBeTruthy();
});
