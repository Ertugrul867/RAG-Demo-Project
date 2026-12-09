from types import SimpleNamespace
import json
import pytest
from core import chunk_text,index_documents,extract,retrieve,answer_question,evaluate,DEMO_FILES

def test_chunks_are_bounded():
    chunks=list(chunk_text('word '*500, size=100,overlap=10))
    assert len(chunks)>1 and all(0<len(c)<=100 for c in chunks)

def test_empty_and_unsupported():
    with pytest.raises(ValueError): index_documents([('empty.txt',b'')])
    with pytest.raises(ValueError): extract('file.exe',b'abc')

def test_email():
    pages=extract(*DEMO_FILES[-1]); assert 'Next' not in pages[0][1] and 'next Tuesday' in pages[0][1]

def test_retrieval():
    chunks=index_documents(DEMO_FILES); hits=retrieve('priority 1 initial response',chunks,1)
    assert hits[0]['source']=='Customer support SLA.txt'

def test_no_match():
    result=answer_question('xylophone astrophysics',index_documents(DEMO_FILES));assert not result['grounded'] and result['citations']==[]

def test_extractive():
    result=answer_question('purchase approval',index_documents(DEMO_FILES)); assert result['grounded'] and result['mode']=='extractive' and 'No language model' not in result['answer'] # labelled separately below
    assert 'no language model was used' in result['answer']

def fake_client(output):
    def embeddings(**kwargs):return SimpleNamespace(data=[SimpleNamespace(index=i,embedding=[1.,0.]) for i,_ in enumerate(kwargs['input'])])
    return SimpleNamespace(embeddings=SimpleNamespace(create=embeddings),responses=SimpleNamespace(create=lambda **kwargs:SimpleNamespace(output_text=json.dumps(output))))

def gen(*statements,sufficient=True):
    return {'sufficient':sufficient,'statements':[{'text':s,'citations':c} for s,c in statements]}

def test_invalid_citation_rejected():
    c=index_documents(DEMO_FILES); r=answer_question('purchase approval',c,client=fake_client(gen(('bad',['S99']))));assert not r['grounded']

def test_valid_citation_accepted():
    c=index_documents(DEMO_FILES);r=answer_question('purchase approval',c,k=4,client=fake_client(gen(('Manager approval is required.',['S3']))));assert r['grounded'] and r['citations']==['S3'] and r['answer']=='Manager approval is required. [S3]'

def test_evaluation():
    r=evaluate(3);assert r['recall_at_k']==1 and 0<r['mrr']<=1

def test_pdf_page_metadata():
    import io
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, NameObject, DictionaryObject
    w=PdfWriter();page=w.add_blank_page(width=200,height=200)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):w._add_object(font)})})
    stream=DecodedStreamObject();stream.set_data(b'BT /F1 12 Tf 20 100 Td (Policy approved) Tj ET')
    page[NameObject('/Contents')]=w._add_object(stream)
    buf=io.BytesIO();w.write(buf)
    chunks=index_documents([('policy.pdf',buf.getvalue())]);assert chunks[0]['page']==1 and 'Policy approved' in chunks[0]['text']

from core import chunk_pages, tokens

ESSAY=' '.join(f'Zin nummer {i} gaat over rationele keuzetheorie en sociale normen bij samenwerking.' for i in range(40))

def test_chunks_follow_sentence_boundaries():
    chunks=list(chunk_text(ESSAY,size=300,overlap=0))
    assert len(chunks)>1
    assert all(c.startswith('Zin nummer') and c.endswith('samenwerking.') and len(c)<=300 for c in chunks)

def test_chunk_overlap_repeats_whole_sentences():
    chunks=list(chunk_text(ESSAY,size=300,overlap=100))
    for prev,nxt in zip(chunks,chunks[1:]):
        carried=nxt.split('. ')[0]+'.'
        assert prev.endswith(carried)  # the next chunk begins with the previous chunk's last full sentence

def test_long_sentence_is_split_at_word_boundaries():
    text=' '.join(['woord']*200)+'.'
    chunks=list(chunk_text(text,size=100,overlap=0))
    assert all(len(c)<=100 and set(c.rstrip('.').split())=={'woord'} for c in chunks)

def test_footnote_marker_ends_sentence():
    chunks=list(chunk_text('Kies de handeling die het meest oplevert.¹ '+'Heath beschrijft dit uitgebreid. '*5,size=60,overlap=0))
    assert chunks[0]=='Kies de handeling die het meest oplevert.¹'

def test_sentence_across_page_break_stays_intact():
    pages=[(1,'Eerste zin. Heath beschrijft instrumentele'),(2,'rationaliteit als eenvoudig. Derde zin.')]
    chunks=list(chunk_pages(pages,size=60,overlap=0))
    assert (1,'Heath beschrijft instrumentele rationaliteit als eenvoudig.') in chunks
    assert chunks[-1]==(2,'Derde zin.')

def test_question_words_are_stopwords():
    assert tokens('Waarom is dit zo overtuigend?')==['overtuigend']
    assert tokens('Why is this so convincing?')==['so','convincing']

def test_duplicate_passages_are_not_returned_twice():
    sla=DEMO_FILES[1]
    chunks=index_documents(DEMO_FILES+[('SLA copy.txt',sla[1])])
    hits=retrieve('priority 1 initial response',chunks,3)
    assert hits[0]['source'] in ('Customer support SLA.txt','SLA copy.txt')
    assert sum(h['source'] in ('Customer support SLA.txt','SLA copy.txt') for h in hits)==1

from core import parse_generation

def test_each_sentence_gets_its_own_sources():
    text=json.dumps(gen(('Normen zijn nodig.',['S14']),('Heath sluit hierop aan.',['S14','S15'])))
    assert parse_generation(text,{'S14','S15','S2'})==('Normen zijn nodig. [S14] Heath sluit hierop aan. [S14][S15]',['S14','S15'])

@pytest.mark.parametrize('sentence',['Normen zijn nodig [S14].','Normen zijn nodig (S14).','Normen zijn nodig [S14, S15].'])
def test_ids_in_text_are_not_duplicated(sentence):
    answer,_=parse_generation(json.dumps(gen((sentence,['S14']))),{'S14','S15'})
    assert answer.count('S14')==1 and answer.endswith('[S14]')

def test_fenced_json_accepted():
    text='```json\n'+json.dumps(gen(('Ja.',['S1'])))+'\n```'
    assert parse_generation(text,{'S1'})[1]==['S1']

@pytest.mark.parametrize('payload,reason',[
    ('not json','not_json'),
    (json.dumps(gen(('Ja.',['S1']),sufficient=False)),'insufficient'),
    (json.dumps(gen(('Ja.',['S1']),('Zonder bron.',[]))),'uncited_statement'),
    (json.dumps(gen(('Ja.',['S9']))),'unknown_citation'),
    (json.dumps(gen()),'no_statements'),
    (json.dumps({'sufficient':True,'statements':[{'text':'Ja.','citations':'S1'}]}),'bad_shape'),
    (json.dumps({'answer':'Ja [S1].','citations':['S1'],'sufficient':True}),'bad_shape')])
def test_rejections_carry_reason(payload,reason):
    with pytest.raises(ValueError,match=reason): parse_generation(payload,{'S1'})

def test_insufficient_answer_is_explained():
    c=index_documents(DEMO_FILES); r=answer_question('purchase approval',c,client=fake_client(gen(sufficient=False)))
    assert not r['grounded'] and r['reason']=='insufficient' and 'insufficient' in r['answer']

def test_structured_output_requested():
    seen={}
    client=fake_client(gen(('Approval.',['S3'])))
    create=client.responses.create
    client.responses.create=lambda **kw:(seen.update(kw),create(**kw))[1]
    answer_question('purchase approval',index_documents(DEMO_FILES),client=client)
    assert seen['text']['format']['type']=='json_schema' and seen['text']['format']['strict']
