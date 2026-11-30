import re
SKILLS = {
 'Python':['python'], 'JavaScript':['javascript','js'], 'TypeScript':['typescript'], 'Java':['java'],
 'SQL':['sql','postgresql','mysql','sqlite'], 'React':['react','reactjs'], 'Git':['git','github'],
 'Docker':['docker','containers'], 'Machine learning':['machine learning','scikit-learn'],
 'Deep learning':['deep learning','pytorch','tensorflow'], 'NLP':['nlp','natural language processing','transformers'],
 'DSA':['dsa','data structures','algorithms'], 'OOP':['oop','object oriented','object-oriented'],
 'Operating systems':['operating systems','linux'], 'Networking':['networking','tcp','http'],
 'Communication':['communication','presentations','public speaking'], 'FastAPI':['fastapi'],
 'Kotlin':['kotlin'], 'Firebase':['firebase'], 'Testing':['testing','pytest','jest','unit tests']
}
def extract(text):
    return {skill:next((alias for alias in aliases if re.search(r'(?<!\w)'+re.escape(alias)+r'(?!\w)',text,re.I)),None) for skill,aliases in SKILLS.items() if any(re.search(r'(?<!\w)'+re.escape(a)+r'(?!\w)',text,re.I) for a in aliases)}
ROLES = {
 'Frontend developer':['JavaScript','TypeScript','React','Git','Testing'],
 'Backend developer':['Python','SQL','FastAPI','Docker','Testing'],
 'ML engineer':['Python','Machine learning','Deep learning','SQL','Git'],
 'Android developer':['Kotlin','Firebase','OOP','Git','Testing']
}
