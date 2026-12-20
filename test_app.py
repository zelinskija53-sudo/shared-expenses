from fastapi.testclient import TestClient
import app as service
def test_flow(tmp_path,monkeypatch):
    monkeypatch.setattr(service,'DB_PATH',tmp_path/'t.db')
    with TestClient(service.app) as c:
        a=c.post('/people',json={'name':'Аня'}).json(); c.post('/people',json={'name':'Борис'})
        assert c.post('/expenses',json={'title':'Такси','amount':10000,'payer_id':a['id']}).status_code==201
        assert [x['balance'] for x in c.get('/balances').json()['balances']]==[5000,-5000]
def test_missing_payer(tmp_path,monkeypatch):
    monkeypatch.setattr(service,'DB_PATH',tmp_path/'t.db')
    with TestClient(service.app) as c: assert c.post('/expenses',json={'title':'Такси','amount':100,'payer_id':7}).status_code==404
