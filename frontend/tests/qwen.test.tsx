import React from 'react';
import {afterEach,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,cleanup,waitFor} from '@testing-library/react';
import QwenCoach from '../src/modules/QwenCoach';
import {api} from '../src/api';
vi.mock('../src/api',()=>({api:vi.fn()}));
afterEach(()=>{cleanup();vi.clearAllMocks()});
it('routes coaching and blocks double submission while pending',async()=>{
 let finish!:(value:unknown)=>void;vi.mocked(api).mockImplementation(()=>new Promise(resolve=>{finish=resolve}));
 render(<QwenCoach page="coding"/>);
 fireEvent.change(screen.getByLabelText('Your question and context'),{target:{value:'Explain binary search complexity'}});
 fireEvent.change(screen.getByLabelText('Response language'),{target:{value:'Hinglish'}});
 const form=screen.getByRole('button',{name:'Ask Qwen'}).closest('form')!;fireEvent.submit(form);fireEvent.submit(form);
 expect(api).toHaveBeenCalledTimes(1);expect(api).toHaveBeenCalledWith('/coach','POST',{task:'coding',prompt:'Explain binary search complexity',language:'Hinglish'});
 finish({answer:'Binary search halves the search range.',model:'qwen2.5:1.5b'});
 await waitFor(()=>expect(screen.getByText('Binary search halves the search range.')).toBeTruthy());
});
it('shows a model failure and permits retry',async()=>{
 vi.mocked(api).mockRejectedValue(new Error('Ollama unavailable'));
 render(<QwenCoach page="resumes"/>);fireEvent.change(screen.getByLabelText('Your question and context'),{target:{value:'Review this resume please'}});
 fireEvent.submit(screen.getByRole('button',{name:'Ask Qwen'}).closest('form')!);
 await waitFor(()=>expect(screen.getByRole('alert').textContent).toContain('Ollama unavailable'));
 expect((screen.getByRole('button',{name:'Ask Qwen'}) as HTMLButtonElement).disabled).toBe(false);
});
