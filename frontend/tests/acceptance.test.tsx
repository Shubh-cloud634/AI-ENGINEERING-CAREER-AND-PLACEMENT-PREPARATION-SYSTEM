import React from 'react';
import {afterEach,beforeEach,describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,cleanup,waitFor} from '@testing-library/react';
import Auth from '../src/modules/Auth';
import InterviewMonitor from '../src/modules/InterviewMonitor';
import InterviewSessionTools from '../src/modules/InterviewSessionTools';
import {api} from '../src/api';
vi.mock('../src/api',()=>({api:vi.fn(),setCsrf:vi.fn()}));
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.clearAllMocks()});

it('blocks mismatched registration confirmation before sending credentials',()=>{
 render(<Auth onLogin={vi.fn()}/>);fireEvent.click(screen.getByRole('button',{name:'Create an account'}));
 fireEvent.change(screen.getByLabelText('Your name'),{target:{value:'Test Student'}});
 fireEvent.change(screen.getByLabelText('Email address'),{target:{value:'fixture@example.test'}});
 fireEvent.change(screen.getByLabelText(/^Password/),{target:{value:'a-long-fixture-password'}});
 fireEvent.change(screen.getByLabelText('Confirm password'),{target:{value:'a-different-fixture-password'}});
 fireEvent.submit(screen.getByRole('button',{name:'Create account'}).closest('form')!);
 expect(screen.getByRole('alert').textContent).toContain('Passwords do not match');expect(api).not.toHaveBeenCalled();
});

it('disables repeated login clicks while a request is pending',async()=>{
 let finish!:(value:unknown)=>void;vi.mocked(api).mockImplementation(()=>new Promise(resolve=>{finish=resolve}));const login=vi.fn();
 render(<Auth onLogin={login}/>);
 fireEvent.change(screen.getByLabelText('Email address'),{target:{value:'fixture@example.test'}});
 fireEvent.change(screen.getByLabelText(/^Password/),{target:{value:'a-long-fixture-password'}});
 const button=screen.getByRole('button',{name:'Sign in'});fireEvent.click(button);fireEvent.click(button);
 expect(api).toHaveBeenCalledTimes(1);expect((button as HTMLButtonElement).disabled).toBe(true);
 finish({user:{name:'Test'},csrf:'fixture'});await waitFor(()=>expect(login).toHaveBeenCalledTimes(1));
});

function mediaSetup(){
 const videoTrack={enabled:true,stop:vi.fn(),onended:null};const audioTrack={enabled:true,stop:vi.fn(),onended:null};
 const media={getTracks:()=>[videoTrack,audioTrack],getVideoTracks:()=>[videoTrack],getAudioTracks:()=>[audioTrack]};
 const getUserMedia=vi.fn().mockResolvedValue(media);
 Object.defineProperty(navigator,'mediaDevices',{configurable:true,value:{getUserMedia,enumerateDevices:vi.fn().mockResolvedValue([])}});
 vi.spyOn(HTMLMediaElement.prototype,'play').mockResolvedValue();
 const close=vi.fn().mockResolvedValue(undefined);
 vi.stubGlobal('AudioContext',class{resume=()=>Promise.resolve();close=close;createAnalyser=()=>({fftSize:256,getByteTimeDomainData:(x:Uint8Array)=>x.fill(128)});createMediaStreamSource=()=>({connect:vi.fn()})});
 vi.stubGlobal('requestAnimationFrame',vi.fn().mockReturnValue(1));vi.stubGlobal('cancelAnimationFrame',vi.fn());
 return {videoTrack,audioTrack,media,getUserMedia,close};
}

it('starts devices once, supports mute and floating preview, then releases devices',async()=>{
 const {getUserMedia,videoTrack,audioTrack,close}=mediaSetup();const view=render(<InterviewMonitor/>);
 const start=screen.getByRole('button',{name:'Start camera / microphone'});fireEvent.click(start);fireEvent.click(start);
 await screen.findByRole('button',{name:'Stop devices'});expect(getUserMedia).toHaveBeenCalledTimes(1);
 fireEvent.click(screen.getByRole('button',{name:'Mic on'}));expect(audioTrack.enabled).toBe(false);
 fireEvent.click(screen.getByRole('button',{name:'Float preview'}));expect(document.querySelector('.pinned-preview')).not.toBeNull();
 view.unmount();expect(videoTrack.stop).toHaveBeenCalled();expect(audioTrack.stop).toHaveBeenCalled();expect(close).toHaveBeenCalled();
});

it('releases late permission results after navigating away',async()=>{
 const {getUserMedia,media,videoTrack,audioTrack}=mediaSetup();let finish!:(m:unknown)=>void;getUserMedia.mockImplementation(()=>new Promise(resolve=>{finish=resolve}));
 const view=render(<InterviewMonitor/>);fireEvent.click(screen.getByRole('button',{name:'Start camera / microphone'}));view.unmount();finish(media);
 await waitFor(()=>expect(videoTrack.stop).toHaveBeenCalled());expect(audioTrack.stop).toHaveBeenCalled();
});

it('shows a recoverable denied-permission error',async()=>{
 const {getUserMedia}=mediaSetup();getUserMedia.mockRejectedValue(new DOMException('Denied','NotAllowedError'));
 render(<InterviewMonitor/>);fireEvent.click(screen.getByRole('button',{name:'Start camera / microphone'}));
 await waitFor(()=>expect(screen.getByRole('alert').textContent).toContain('Permission was declined'));
 expect((screen.getByRole('button',{name:'Start camera / microphone'}) as HTMLButtonElement).disabled).toBe(false);
});

it('deduplicates blur and hidden-tab events and pauses monitoring',()=>{
 render(<InterviewSessionTools/>);fireEvent.click(screen.getByRole('button',{name:'Start focus session'}));
 fireEvent(window,new Event('blur'));Object.defineProperty(document,'visibilityState',{configurable:true,value:'hidden'});fireEvent(document,new Event('visibilitychange'));
 expect(screen.getByText('Focus changes').parentElement?.textContent).toContain('1');
 Object.defineProperty(document,'visibilityState',{configurable:true,value:'visible'});fireEvent(window,new Event('focus'));
 fireEvent.click(screen.getByRole('button',{name:'Pause timer'}));fireEvent(window,new Event('blur'));
 expect(screen.getByText('Focus changes').parentElement?.textContent).toContain('1');
});

it('prevents overlapping fullscreen requests',async()=>{
 let finish!:()=>void;const request=vi.fn(()=>new Promise<void>(resolve=>{finish=resolve}));
 Object.defineProperty(document.documentElement,'requestFullscreen',{configurable:true,value:request});
 render(<InterviewSessionTools/>);const button=screen.getByRole('button',{name:'Enter fullscreen'});fireEvent.click(button);fireEvent.click(button);
 expect(request).toHaveBeenCalledTimes(1);expect((button as HTMLButtonElement).disabled).toBe(true);finish();
 await waitFor(()=>expect((button as HTMLButtonElement).disabled).toBe(false));
});

it('auto-starts monitoring once in StrictMode and stops it with the session',async()=>{
 const {getUserMedia,videoTrack,audioTrack}=mediaSetup();
 const view=render(<React.StrictMode><InterviewMonitor active/></React.StrictMode>);
 await screen.findByRole('button',{name:'Stop devices'});expect(getUserMedia).toHaveBeenCalledTimes(1);
 view.rerender(<React.StrictMode><InterviewMonitor active={false}/></React.StrictMode>);
 expect(videoTrack.stop).toHaveBeenCalled();expect(audioTrack.stop).toHaveBeenCalled();
});

it('cancels a pending device request and stops its late stream',async()=>{
 const {getUserMedia,media,videoTrack}=mediaSetup();let finish!:(m:unknown)=>void;getUserMedia.mockImplementation(()=>new Promise(r=>{finish=r}));
 render(<InterviewMonitor active/>);await screen.findByRole('button',{name:'Cancel device request'});
 fireEvent.click(screen.getByRole('button',{name:'Cancel device request'}));expect((screen.getByRole('button',{name:'Start camera / microphone'}) as HTMLButtonElement).disabled).toBe(false);
 finish(media);await waitFor(()=>expect(videoTrack.stop).toHaveBeenCalled());
});

it('rejects late permission after controlled session completion and blocks restart',async()=>{
 const {getUserMedia,media,videoTrack}=mediaSetup();let finish!:(m:unknown)=>void;getUserMedia.mockImplementation(()=>new Promise(r=>{finish=r}));
 const view=render(<InterviewMonitor active/>);await screen.findByRole('button',{name:'Cancel device request'});
 view.rerender(<InterviewMonitor active={false}/>);finish(media);await waitFor(()=>expect(videoTrack.stop).toHaveBeenCalled());
 expect((screen.getByRole('button',{name:'Start a session to enable devices'}) as HTMLButtonElement).disabled).toBe(true);
});
