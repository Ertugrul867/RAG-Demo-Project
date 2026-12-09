from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

def test_home():
    assert 'KnowledgeOps' in client.get('/').text
    assert client.get('/static/app.js').status_code==200

def test_demo_ask():
    chunks=client.get('/api/demo').json()['chunks']
    response=client.post('/api/ask',json={'question':'procurement approval purchase','chunks':chunks,'k':2})
    assert response.status_code==200 and response.json()['citations']

def test_index_text():
    r=client.post('/api/index',files={'files':('policy.txt',b'Employee handbook','text/plain')})
    assert r.status_code==200 and r.json()['chunks'][0]['text']=='Employee handbook'

def test_index_unsupported():
    assert client.post('/api/index',files={'files':('bad.exe',b'bad','application/octet-stream')}).status_code==400

def test_ai_requires_key():
    chunks=client.get('/api/demo').json()['chunks'];assert client.post('/api/ask',json={'question':'approval','chunks':chunks,'mode':'ai'}).status_code==400

def test_duplicates_rejected():
    c=client.get('/api/demo').json()['chunks'][0];assert client.post('/api/ask',json={'question':'hello','chunks':[c,c]}).status_code==422

def test_evaluation_endpoint():
    assert client.get('/api/evaluate?k=3').status_code==200 and client.get('/api/evaluate?k=0').status_code==400
