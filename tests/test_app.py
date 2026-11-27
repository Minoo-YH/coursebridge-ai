from app import app

def test_audit(monkeypatch):
    monkeypatch.setitem(app.config, "AI_PROVIDER_FACTORY", lambda: None)
    r=app.test_client().post('/api/audit',json={'ects':5,'hours':[36,48,40,37],'sources':{'outcomes':'A','materials':'B','exam':'C'}})
    assert r.status_code==200
    assert r.json['difference']==26
    assert r.json['mode']=='calculation-only'

def test_invalid():
    assert app.test_client().post('/api/audit',json={}).status_code==400

def test_home():
    assert app.test_client().get('/').status_code==200
