"""Build 800-question review packs per category; never auto-create SFT approval.
Original prompts are scenario variants, not 800 independent competencies.
"""
import json,hashlib,re,csv,random
from pathlib import Path
ROOT=Path('ml/data/placement-catalog');OUT=Path('data/question-packs')
TOPICS={
 'hr':['introducing yourself','motivation for this role','career direction','learning a new skill','choosing an employer','explaining a career gap','discussing a weakness','discussing a strength','receiving feedback','salary expectations','relocation preferences','working arrangements','availability and notice','choosing between offers','asking the recruiter questions','explaining a project contribution','handling rejection','professional ethics','setting realistic expectations','explaining a change of field'],
 'behavioral':['conflict resolution','taking ownership','meeting a deadline','admitting a mistake','giving constructive feedback','receiving difficult feedback','prioritizing competing tasks','leading without authority','including a quiet teammate','adapting to changed requirements','resolving an ambiguous request','raising a quality concern','handling a failed experiment','making a trade-off','learning from a setback','negotiating responsibilities','helping a struggling teammate','disagreeing respectfully','communicating a delay','protecting confidential information'],
 'system_design':['an appointment booking service','a notification service','a file sharing service','a campus job board','an interview scheduling service','a quiz delivery service','a coding submission service','a video meeting service','a search service','an analytics dashboard','a payment reconciliation service','a chat service','a learning recommendation service','a document processing service','an authentication service','an event ticketing service','an audit logging service','a feature flag service','a task queue','a rate limiting service'],
 'project_discussion':['requirements gathering','architecture decisions','database schema','API contracts','authentication','authorization','password storage','input validation','error handling','test strategy','deployment','observability','performance bottlenecks','accessibility','privacy','data migrations','concurrent requests','offline behavior','dependency choices','measuring project impact'],
 'study_planning':['Python fundamentals','SQL joins','data structures','algorithm complexity','operating systems','computer networks','object oriented design','database transactions','web APIs','frontend state','software testing','Git collaboration','container deployment','security fundamentals','system design','quantitative aptitude','logical reasoning','business writing','behavioral interviews','project presentation'],
 'verbal':['a deadline update','a clarification request','a polite disagreement','a meeting summary','a bug report','a project handover','a request for feedback','a customer explanation','a prioritization proposal','an interview follow-up','a status report','an apology for a mistake','a technical concept explanation','an invitation to collaborate','a summary of trade-offs','an escalation message','a correction to an earlier statement','a short presentation opening','a recommendation with evidence','a request for resources'],
}
CONTEXTS=['a four-person college capstone team','a first internship at a small startup','a volunteer technology project','a remote student collaboration','a hackathon team preparing a demo','a campus placement preparation group','an open-source contribution with a mentor','a junior engineering team maintaining an existing service']
CONSTRAINTS=['you have only two days before the next checkpoint','two stakeholders disagree about the priority','important requirements are incomplete','the available resources have just been reduced','a previous attempt did not achieve its goal']
def source_rows(key):
 p=ROOT/key/'raw.jsonl'
 if not p.exists():raise RuntimeError('Missing completed source: '+key)
 return [json.loads(l) for l in p.read_text(encoding='utf-8').strip().split('\n')]
def item(category,question,source=None,answer=None,options=None,group=None,kind='open_response',rubric=None):
 return {'category':category,'question':question,'answer':answer,'options':options,'question_type':kind,'source':source['source'] if source else 'original:placement-studio-scenarios-v1','revision':source.get('revision') if source else 'v1','license':source.get('license') if source else 'CC0-1.0','origin':'downloaded' if source else 'original-programmatic-scenario','reviewed':False,'answer_status':'source-provided-unverified' if answer is not None else 'not-provided','group_id':group or (source.get('row_sha256') if source else category),'rubric':rubric,'purpose':'practice-review; not approved for SFT'}
def scenarios(category):
 for topic in TOPICS[category]:
  for context in CONTEXTS:
   for constraint in CONSTRAINTS:
    setup=f'Context: {context}; {constraint}.'
    if category=='hr':q=f'{setup} In an HR practice interview, how would you discuss {topic} honestly and professionally? Describe what you would include, what you would ask to clarify, and which personal claims must come from your actual experience.'
    elif category=='behavioral':q=f'{setup} Describe a real example that demonstrates {topic}. Use situation, task, action, result and reflection. If you have no comparable experience, explain a hypothetical approach and label it as hypothetical.'
    elif category=='system_design':q=f'{setup} Design {topic}. Clarify users and workload, sketch components and data flow, define one API, and discuss a failure mode, security requirement and architecture trade-off.'
    elif category=='project_discussion':q=f'{setup} Walk through {topic} in your project. Explain one decision, an alternative you rejected, evidence that supports your choice, and what you would change next.'
    elif category=='study_planning':q=f'{setup} Build a preparation plan for {topic}. State assumptions about current knowledge, choose a small practical exercise, define a measurable checkpoint, and explain how you would adapt after a failed checkpoint.'
    else:q=f'{setup} Write {topic} in 80 to 120 words for a nontechnical reader. State the purpose clearly, separate facts from assumptions, and end with a specific next action.'
    yield item(category,q,group=f'original:{category}:{topic}',rubric=['Addresses the requested topic and constraints','Uses specific evidence or clearly labelled assumptions','Explains reasoning and next steps','Avoids invented personal achievements'])
GLOBAL_QUESTIONS=set()
def unique_take(rows,n=800):
 seen=set();out=[]
 for r in rows:
  key=re.sub(r'\s+',' ',r['question']).strip().casefold()
  if key in seen or key in GLOBAL_QUESTIONS:continue
  seen.add(key);GLOBAL_QUESTIONS.add(key);out.append(r)
  if len(out)==n:return out
 raise ValueError(f'Only {len(out)} distinct questions; target is {n}')
def main():
 GLOBAL_QUESTIONS.clear()
 OUT.mkdir(parents=True,exist_ok=True);packs={};bank=source_rows('interview_bank');mcq=source_rows('placement_mcq')
 def mcqs(category,section):
  for s in mcq:
   r=s['raw']
   if r['section']!=section:continue
   opts={k:r[k] for k in 'ABCD'}
   if r['answer'] not in opts:continue
   yield item(category,r['question'],s,r['answer'],opts,kind='mcq',group='mcq:'+r['topic'])
 for category,section in [('mcq_ai_ml','AI & ML'),('mcq_frontend','React Engineer'),('mcq_devops','DevOps Engineer'),('mcq_sap','SAP Engineer')]:packs[category]=unique_take(mcqs(category,section))
 packs['coding']=unique_take(item('coding',s['raw']['instruction']+'\n'+s['raw'].get('input',''),s,s['raw']['output'],group='coding:'+s['row_sha256'],kind='coding') for s in source_rows('coding_alpaca'))
 packs['sql']=unique_take(item('sql',s['raw']['context']+'\nTask: '+s['raw']['question'],s,s['raw']['answer'],group='sql-schema:'+hashlib.sha256(s['raw']['context'].encode()).hexdigest(),kind='sql') for s in source_rows('sql'))
 packs['aptitude']=unique_take(item('aptitude',s['raw']['question'],s,s['raw']['answer'],kind='math') for s in source_rows('aptitude_math'))
 packs['technical_cs']=unique_take(item('technical_cs',s['raw']['question'],s,group='cs:'+s['raw']['subject']) for s in bank if s['raw']['subject'] in ['DSA','Operating Systems','DBMS & SQL','Computer Networks','OOP','Machine Learning','Statistics & Analytics','Programming Fundamentals','Cloud & Security'])
 for category,subject in [('behavioral','Behavioral / HR'),('system_design','System Design'),('verbal','Verbal Ability')]:
  existing=list(mcqs(category,'Verbal Ability')) if category=='verbal' else []
  existing.extend(item(category,s['raw']['question'],s,group='bank:'+subject) for s in bank if s['raw']['subject']==subject)
  packs[category]=unique_take([*existing,*scenarios(category)])
 for category in ['hr','project_discussion','study_planning']:packs[category]=unique_take(scenarios(category))
 logic=list(mcqs('logical_reasoning','Logical Reasoning'))
 logic.extend(item('logical_reasoning',s['raw']['question'],s,group='bank:logical') for s in bank if s['raw']['subject']=='Logical Reasoning')
 for step in range(2,12):
  for start in range(1,31):
   seq=[start+step*i for i in range(5)];q='Using a constant difference, what is the next number in this sequence: '+', '.join(map(str,seq))+'?'
   r=item('logical_reasoning',q,answer=str(start+5*step),group='original:arithmetic-sequence',kind='math');r['answer_status']='programmatically-verified';logic.append(r)
 packs['logical_reasoning']=unique_take(logic)
 resumes=[]
 for s in source_rows('resume'):
  r=s['raw'];q='Review this synthetic resume for a '+r['role']+' preparation plan. Identify evidenced skills and three questions needed before recommending next steps. Do not invent achievements.\n'+json.dumps(r,ensure_ascii=False)
  resumes.append(item('resume_jd',q,s,group='resume:'+r['resume_id']))
 packs['resume_jd']=unique_take(resumes)
 packs['communication_hinglish']=unique_take(item('communication_hinglish',s['raw']['user_message'],s,s['raw']['assistant_response'],group='hinglish:'+s['raw']['scenario']) for s in source_rows('hinglish'))
 report={}
 for category,rows in packs.items():
  mcq_count=sum(r['question_type']=='mcq' for r in rows)
  targets=['ABCD'[i%4] for i in range(mcq_count)]
  random.Random('placement-option-balance-v1:'+category).shuffle(targets)
  mcq_index=0
  for i,r in enumerate(rows):
   r['id']=category+'-'+str(i+1).zfill(4)
   if r['question_type']=='mcq':
    old=r['options'];original_answer=r['answer'];target=targets[mcq_index];mapping={k:k for k in 'ABCD'}
    mapping[target],mapping[original_answer]=mapping[original_answer],mapping[target]
    r['options']={k:old[mapping[k]] for k in 'ABCD'};r['answer']=target
    r['option_mapping_new_to_source']=mapping;r['source_answer_letter']=original_answer
    assert r['options'][target]==old[original_answer]
    mcq_index+=1
  data=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows);(OUT/(category+'.jsonl')).write_text(data,encoding='utf-8',newline='\n')
  with (OUT/(category+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
   writer=csv.DictWriter(f,fieldnames=['id','category','question','options','answer','question_type','answer_status','source','license','origin','group_id','rubric']);writer.writeheader();writer.writerows({k:json.dumps(r[k],ensure_ascii=False) if isinstance(r[k],(dict,list)) else r[k] for k in writer.fieldnames} for r in rows)
  report[category]={'questions':len(rows),'with_answers':sum(r['answer'] is not None for r in rows),'original':sum(r['origin'].startswith('original') for r in rows),'sha256':hashlib.sha256(data.encode()).hexdigest()}
 (OUT/'manifest.json').write_text(json.dumps({'target_per_category':800,'total':sum(x['questions'] for x in report.values()),'reviewed':False,'categories':report},indent=2),encoding='utf-8')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
