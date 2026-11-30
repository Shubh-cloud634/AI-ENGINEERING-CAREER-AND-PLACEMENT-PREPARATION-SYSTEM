import React from 'react';
import {afterEach,it,expect,vi} from 'vitest';
import {render,screen,waitFor,act,cleanup} from '@testing-library/react';
import App from '../src/App';
import {api,setCsrf} from '../src/api';
vi.mock('../src/modules/Dashboard',()=>({default:()=> <div>Signed in test dashboard</div>}));
afterEach(()=>{cleanup();setCsrf('');vi.unstubAllGlobals();vi.restoreAllMocks();location.hash=''});
const response=(status:number,data:unknown)=>new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json'}});
it('returns an authenticated user to sign in when the server expires the session',async()=>{
 vi.stubGlobal('fetch',vi.fn().mockResolvedValueOnce(response(200,{user:{id:1,name:'Test',email:'test@example.test',role:'student',profile:{}},csrf:'current'})).mockResolvedValueOnce(response(401,{detail:'Session expired'})));
 render(<App/>);await screen.findByText('Signed in test dashboard');
 await act(async()=>{await expect(api('/profile')).rejects.toThrow('Session expired')});
 await waitFor(()=>expect(screen.getByRole('button',{name:'Sign in'})).toBeTruthy());
 expect(screen.getByRole('alert').textContent).toContain('Your session expired');
 expect(screen.queryByText('Signed in test dashboard')).toBeNull();
});
it('does not expire a newer login for an old pending unauthorized response',async()=>{
 let finish!:(r:Response)=>void;vi.stubGlobal('fetch',vi.fn(()=>new Promise(resolve=>{finish=resolve})));
 const expired=vi.fn();window.addEventListener('placement:session-expired',expired);
 setCsrf('old');const pending=api('/profile');setCsrf('new');finish(response(401,{detail:'Old request'}));
 await expect(pending).rejects.toThrow('Old request');expect(expired).not.toHaveBeenCalled();window.removeEventListener('placement:session-expired',expired);
});
it('wrong login credentials do not emit a session expiry event',async()=>{
 vi.stubGlobal('fetch',vi.fn().mockResolvedValue(response(401,{detail:'Invalid credentials'})));setCsrf('old');const expired=vi.fn();window.addEventListener('placement:session-expired',expired);
 await expect(api('/auth/login','POST',{})).rejects.toThrow('Invalid credentials');expect(expired).not.toHaveBeenCalled();window.removeEventListener('placement:session-expired',expired);
});
