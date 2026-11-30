import json, secrets
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..db import get_db, User
from ..security import identity
from ..records import save, owned, history
router=APIRouter(prefix='/quizzes',tags=['Quizzes'])
BANK=[
 ('DSA','What is binary search time complexity on a sorted array?',['O(n)','O(log n)','O(n²)','O(1)'],1,'Each comparison halves the remaining search interval.'),
 ('DSA','Which structure implements FIFO?',['Stack','Queue','Tree','Set'],1,'A queue removes items in the order they were added.'),
 ('DSA','What does a hash collision mean?',['Two keys map to one bucket','A missing key','An empty array','A sorted table'],0,'Different keys can have the same hash bucket; chaining or probing resolves it.'),
 ('DSA','Which traversal finds shortest paths in an unweighted graph?',['DFS','Inorder','BFS','Postorder'],2,'BFS explores vertices by increasing number of edges from the source.'),
 ('SQL','Which clause filters grouped results?',['WHERE','HAVING','ORDER BY','LIMIT'],1,'HAVING filters groups after aggregation; WHERE filters rows before grouping.'),
 ('SQL','What does an INNER JOIN return?',['All left rows','All right rows','Matching rows from both tables','All rows'],2,'An inner join keeps pairs satisfying the join predicate.'),
 ('SQL','What does COUNT(column) exclude?',['Zero','NULL','Duplicates','Negative values'],1,'COUNT(column) counts non-NULL values; COUNT(*) counts rows.'),
 ('SQL','What does a primary key guarantee?',['Ordering','Unique and non-null identity','Encryption','A foreign table'],1,'A primary key uniquely identifies each row and cannot be NULL.'),
 ('Python','Which Python collection is immutable?',['list','dict','set','tuple'],3,'A tuple cannot have its elements reassigned, though contained objects may be mutable.'),
 ('Python','What does a generator yield?',['All values at once','Values lazily','Only strings','A new process'],1,'Generators suspend and resume, producing values on demand.'),
 ('Python','Which handles resource cleanup?',['with','global','lambda','pass'],0,'A context manager used by with runs exit logic even when an exception occurs.'),
 ('Python','What is the result of bool([])?',['True','False','None','Error'],1,'Empty containers are false in boolean contexts.'),
 ('OOP','What is encapsulation?',['Hiding all code','Bundling state with controlled access','Copying classes','Sorting objects'],1,'Encapsulation combines data and behavior behind a defined interface.'),
 ('OOP','What enables different implementations behind one interface?',['Polymorphism','Compilation','Serialization','Indexing'],0,'Polymorphism lets callers use a common interface with different implementations.'),
 ('OOP','Composition describes which relationship?',['Is-a','Has-a','Equal-to','Sorted-by'],1,'Composition builds an object from component objects.'),
 ('OOP','What is an abstract class used for?',['Defining shared contracts and behavior','Encrypting data','Indexing arrays','Stopping inheritance'],0,'Abstract classes define interfaces and optional shared implementation for concrete subclasses.')
]
class Start(BaseModel): topic:str
class Submit(BaseModel): answers:dict[str,int]
@router.get('/topics')
def topics(user:User=Depends(identity)): return sorted({q[0] for q in BANK})
@router.post('/start')
def start(body:Start,user:User=Depends(identity),db:Session=Depends(get_db)):
    selected=[i for i,q in enumerate(BANK) if q[0]==body.topic]
    if not selected: raise HTTPException(422,'Unknown quiz topic.')
    secrets.SystemRandom().shuffle(selected)
    return save(db,user,'quiz-pending',{'topic':body.topic,'questions':[{'id':str(i),'question':BANK[i][1],'options':BANK[i][2]} for i in selected]})
@router.post('/{quiz_id}/submit')
def submit(quiz_id:int,body:Submit,user:User=Depends(identity),db:Session=Depends(get_db)):
    record=owned(db,user,quiz_id,'quiz-pending'); data=json.loads(record.data)
    if set(body.answers)!={q['id'] for q in data['questions']} or any(v not in range(4) for v in body.answers.values()): raise HTTPException(422,'Answer every question with an option from 0 to 3.')
    results=[{**q,'selected':body.answers[q['id']],'correct':BANK[int(q['id'])][3],'explanation':BANK[int(q['id'])][4]} for q in data['questions']]
    score=round(100*sum(q['selected']==q['correct'] for q in results)/len(results))
    from sqlalchemy import update
    result_data={'topic':data['topic'],'score':score,'results':results}
    changed=db.execute(update(type(record)).where(type(record).id==record.id,type(record).kind=='quiz-pending').values(kind='quiz',data=json.dumps(result_data)))
    if changed.rowcount!=1:
        db.rollback();raise HTTPException(409,'This quiz has already been submitted.')
    db.commit()
    return {'id':record.id,**result_data}
