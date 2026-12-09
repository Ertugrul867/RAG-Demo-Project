"""FastAPI entry point; all data is request-scoped."""
from pathlib import Path
from typing import Annotated
from fastapi import FastAPI, File, UploadFile, HTTPException, Header
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, model_validator
import os
from core import index_documents, answer_question, evaluate, DEMO_FILES, MAX_BYTES, MAX_CHUNKS

BASE=Path(__file__).parent
app=FastAPI(title='Enterprise AI Knowledge & Automation System',version='0.1.0')
app.mount('/static',StaticFiles(directory=BASE/'static'),name='static')

class Chunk(BaseModel):
    id: str=Field(pattern=r'^S[1-9][0-9]{0,2}$')
    source: str=Field(max_length=200)
    page: int=Field(ge=1,le=100)
    text: str=Field(min_length=1,max_length=1000)

class Ask(BaseModel):
    question: str=Field(min_length=1,max_length=2000)
    chunks: list[Chunk]=Field(min_length=1,max_length=MAX_CHUNKS)
    k: int=Field(default=4,ge=1,le=8)
    mode: str=Field(default='demo',pattern='^(demo|ai)$')
    @model_validator(mode='after')
    def unique_ids(self):
        if len({c.id for c in self.chunks})!=len(self.chunks): raise ValueError('Duplicate source IDs')
        return self

@app.get('/')
def home(): return FileResponse(BASE/'static'/'index.html')

@app.get('/api/demo')
def demo(): return {'chunks':index_documents(DEMO_FILES)}

@app.post('/api/index')
async def index(files: Annotated[list[UploadFile],File()]):
    if not 1<=len(files)<=8: raise HTTPException(400,'Upload between one and eight files')
    inputs=[]; total=0
    try:
        for f in files:
            data=await f.read(MAX_BYTES+1); total+=len(data)
            if total>MAX_BYTES: raise ValueError('Total upload exceeds 5 MB')
            inputs.append((f.filename or 'file.txt',data))
        return {'chunks':index_documents(inputs)}
    except Exception as e:
        if isinstance(e,(ValueError,UnicodeError)): raise HTTPException(400,str(e)) from e
        raise HTTPException(400,'Document could not be parsed') from e
    finally:
        for f in files: await f.close()

@app.post('/api/ask')
def ask(body: Ask, authorization: Annotated[str|None,Header()]=None):
    client=None
    if body.mode=='ai':
        # BYOK by default: server key is never used for unauthenticated public requests.
        key=authorization[7:].strip() if authorization and authorization.startswith('Bearer ') else ''
        if not key or len(key)>512: raise HTTPException(400,'Provide your own OpenAI API key in AI mode')
        try:
            from openai import OpenAI
            client=OpenAI(api_key=key,timeout=30,max_retries=0)
        except Exception as e:
            raise HTTPException(503,"Hosted AI client unavailable; install the declared dependencies.") from e
    try:
        return answer_question(body.question,[c.model_dump() for c in body.chunks],body.k,client,os.getenv('OPENAI_MODEL','gpt-4.1-mini'),os.getenv('OPENAI_EMBEDDING_MODEL','text-embedding-3-small'))
    except Exception as e:
        raise HTTPException(502 if client else 400,'AI provider request failed; check your key, model access and quota.' if client else 'Retrieval failed.') from e

@app.get('/api/evaluate')
def eval_demo(k:int=3):
    if not 1<=k<=8: raise HTTPException(400,'k must be 1–8')
    return evaluate(k)
