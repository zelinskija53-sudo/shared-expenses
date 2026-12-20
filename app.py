from contextlib import asynccontextmanager
import os, sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = Path(os.getenv('DB_PATH', 'expenses.db'))
def dbconn():
    c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c
@asynccontextmanager
async def lifespan(_):
    with dbconn() as c:
        c.execute('CREATE TABLE IF NOT EXISTS people(id INTEGER PRIMARY KEY,name TEXT UNIQUE NOT NULL)')
        c.execute('CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY,title TEXT NOT NULL,amount INTEGER NOT NULL CHECK(amount>0),payer_id INTEGER NOT NULL REFERENCES people(id))')
    yield
app=FastAPI(title='Общие расходы',version='1.0.0',description='Учёт совместных трат и балансов участников.',lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])
class Person(BaseModel): name:str=Field(min_length=1,max_length=80)
class Expense(BaseModel): title:str=Field(min_length=1,max_length=120); amount:int=Field(gt=0,description='Копейки'); payer_id:int=Field(gt=0)
@app.get('/')
def root(): return {'service':'Общие расходы','docs':'/docs'}
@app.get('/health',tags=['Сервис'])
def health(): return {'status':'ok'}
@app.post('/people',status_code=201,tags=['Участники'])
def add_person(x:Person):
    try:
        with dbconn() as c:
            cur=c.execute('INSERT INTO people(name) VALUES(?)',(x.name.strip(),)); return {'id':cur.lastrowid,'name':x.name.strip()}
    except sqlite3.IntegrityError: raise HTTPException(409,'Участник уже существует')
@app.get('/people',tags=['Участники'])
def people():
    with dbconn() as c: return [dict(r) for r in c.execute('SELECT id,name FROM people ORDER BY id')]
@app.post('/expenses',status_code=201,tags=['Расходы'])
def add_expense(x:Expense):
    with dbconn() as c:
        if not c.execute('SELECT 1 FROM people WHERE id=?',(x.payer_id,)).fetchone(): raise HTTPException(404,'Плательщик не найден')
        cur=c.execute('INSERT INTO expenses(title,amount,payer_id) VALUES(?,?,?)',(x.title.strip(),x.amount,x.payer_id)); return {'id':cur.lastrowid,**x.model_dump()}
@app.get('/expenses',tags=['Расходы'])
def expenses():
    with dbconn() as c: return [dict(r) for r in c.execute('SELECT e.id,e.title,e.amount,e.payer_id,p.name payer FROM expenses e JOIN people p ON p.id=e.payer_id ORDER BY e.id')]
@app.get('/balances',tags=['Расчёты'])
def balances():
    with dbconn() as c:
        ps=c.execute('SELECT id,name FROM people ORDER BY id').fetchall(); total=c.execute('SELECT COALESCE(SUM(amount),0) FROM expenses').fetchone()[0]
        paid={r['payer_id']:r['sum'] for r in c.execute('SELECT payer_id,SUM(amount) sum FROM expenses GROUP BY payer_id')}
    n=len(ps); base,rem=divmod(total,n) if n else (0,0)
    return {'total':total,'share':base,'balances':[{'id':p['id'],'name':p['name'],'paid':paid.get(p['id'],0),'balance':paid.get(p['id'],0)-base-(i<rem)} for i,p in enumerate(ps)]}
