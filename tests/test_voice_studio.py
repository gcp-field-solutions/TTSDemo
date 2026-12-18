import base64
import io
import wave
from types import SimpleNamespace
import pytest
from fastapi import HTTPException
import voice_studio as v
from voice_contract import VoiceCreate

def wav(seconds=1,rate=24000):
    out=io.BytesIO()
    with wave.open(out,'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(b'\0'*(rate*2*seconds))
    return base64.b64encode(out.getvalue()).decode()

def test_voice_workspace_is_private_and_persistent(client,monkeypatch):
    records={}
    def cloud(method,suffix='',body=None,**kw):
        if method=='POST':
            records['voice_offline']=body['voice'];return {'id':'voice_offline','sample_audio':{'data':wav(),'mime_type':'audio/wav'}}
        if method=='DELETE':records.pop(suffix[1:]);return {}
        if suffix:return records[suffix[1:]]
        return {'voices':[{'id':key,**data} for key,data in records.items()]}
    monkeypatch.setattr(v,'cloud',cloud)
    session=client.get('/api/voices/session')
    assert 'httponly' in session.headers['set-cookie'].lower()
    token=client.cookies.get(v.COOKIE)
    created=client.post('/api/voices',json={'name':'Narrator','description':'An original warm narrator'})
    assert created.status_code==200 and base64.b64decode(created.json()['audio']).startswith(b'RIFF')
    assert client.get('/api/voices?source=mine').json()['voices'][0]['name']=='Narrator'
    client.cookies.clear();client.get('/api/voices/session')
    assert client.get('/api/voices?source=mine').json()['voices']==[]
    assert client.delete('/api/voices/voice_offline').status_code==403
    client.cookies.clear();client.cookies.set(v.COOKIE,token)
    assert client.delete('/api/voices/voice_offline').json()['deleted']

def test_design_remix_schema_and_no_model_field(monkeypatch):
    request=SimpleNamespace(cookies={v.COOKIE:'a'*64})
    body=v.create_body(VoiceCreate(name='Voice',description='Warm fictional narrator'),request)
    assert body['store'] and body['voice']['type']=='VOICE_TYPE_PROMPTED'
    assert 'model' not in body['voice']
    remix=v.create_body(VoiceCreate(mode='remix',name='Remix',description='A brighter delivery',base_voice='Puck'),request)
    assert remix['voice']['prompted']['baseVoice']=='Puck'
    with pytest.raises(HTTPException):v.create_body(VoiceCreate(mode='remix',name='x',description='calm',base_voice='../other'),request)

def test_replication_requires_adult_owner_consent_and_valid_recordings():
    request=SimpleNamespace(cookies={v.COOKIE:'a'*64})
    for r in [VoiceCreate(mode='replicate',name='My voice'),VoiceCreate(mode='replicate',name='My voice',adult_owner_consent=True,source_audio=wav(1),consent_audio=wav(1)),VoiceCreate(mode='replicate',name='My voice',adult_owner_consent=True,source_audio=wav(60,16000),consent_audio=wav(1))]:
        with pytest.raises(HTTPException):v.create_body(r,request)
    body=v.create_body(VoiceCreate(mode='replicate',name='My voice',adult_owner_consent=True,source_audio=wav(60),consent_audio=wav(5)),request)
    assert body['voice']['type']=='VOICE_TYPE_REPLICATED'
    assert set(body['voice']['replicated'])=={'sourceAudio','consentAudio'}

def test_raw_pcm_sample_wrapped_once():
    output=v.wav_audio({'data':base64.b64encode(b'\0'*24000).decode(),'mime_type':'audio/l16;rate=24000;channels=1'})
    with wave.open(io.BytesIO(base64.b64decode(output['audio']))) as f:assert f.getframerate()==24000 and f.getnframes()==12000
    assert v.wav_audio({'data':wav(),'mime_type':'audio/wav'})['bytes']==48044

def test_library_voice_synthesis_uses_modern_voice_field(client,monkeypatch):
    seen=[]
    def cloud(method,suffix='',body=None,**kwargs):
        seen.append((body,kwargs))
        return {'candidates':[{'content':{'parts':[{'inlineData':{'data':wav(),'mimeType':'audio/wav'}}]}}]}
    monkeypatch.setattr(v,'cloud',cloud)
    response=client.post('/api/voices/speak',json={'voice':'library_narrator','text':'Welcome.'})
    assert response.status_code==200
    assert seen[0][0]['generationConfig']['speechConfig']['voiceConfig']=={'voice':'library_narrator'}
    assert client.get('/voices').status_code==200
