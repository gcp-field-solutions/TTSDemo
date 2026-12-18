"""Global Voices API: library, design, remix, consent-based replication and speech."""
import base64
import hashlib
import io
import os
import re
import secrets
import threading
import wave

import google.auth
from google.auth.transport.requests import AuthorizedSession
from fastapi import APIRouter, HTTPException, Request, Response
from voice_contract import VoiceCreate, VoiceSpeech

router = APIRouter(prefix='/api/voices')
COOKIE = 'tts_voice_workspace'
ID = re.compile(r'^[A-Za-z0-9_-]{1,200}$')
lock = threading.Lock()

def cloud(method, suffix='', body=None, params=None, speech_model=None):
    project = os.getenv('GOOGLE_CLOUD_PROJECT','').strip()
    if not project: raise HTTPException(503,'请先配置 GOOGLE_CLOUD_PROJECT 与 ADC。')
    endpoint = f'https://aiplatform.googleapis.com/v1beta1/projects/{project}/locations/global/voices{suffix}'
    if speech_model:
        endpoint = f'https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/publishers/google/models/{speech_model}:generateContent'
    try:
        credentials,_ = google.auth.default(scopes=['https://www.googleapis.com/auth/cloud-platform'])
        with AuthorizedSession(credentials) as session:
            r=session.request(method,endpoint,json=body,params=params,timeout=180)
    except Exception:
        raise HTTPException(502,'声音服务通信失败。创建可能已经提交；请先刷新我的声音，勿连续重复创建。') from None
    if r.status_code>=400:
        hints={400:'输入被拒绝，请检查描述、声音 ID 或授权录音。',403:'请检查 Voices API 权限与 Preview 访问资格。',404:'声音不存在或已失效。',429:'配额不足，请稍后再试。'}
        raise HTTPException(502,f'Voices API 返回 {r.status_code}。'+hints.get(r.status_code,'云端服务暂时不可用。'))
    return r.json() if r.content else {}

def owner(request):
    value=request.cookies.get(COOKIE,'')
    if not re.fullmatch('[a-f0-9]{64}',value):raise HTTPException(401,'请先打开声音工作台。')
    return hashlib.sha256(value.encode()).hexdigest()[:32]

def prefix(request):return f'Demo-{owner(request)} / '
def voice_id(value):
    if not ID.fullmatch(value):raise HTTPException(400,'声音 ID 格式无效。')
    return value

def owned(value,request):
    data=cloud('GET','/'+voice_id(value))
    if not (data.get('display_name') or data.get('displayName') or '').startswith(prefix(request)):
        raise HTTPException(403,'只能管理此浏览器工作台创建的声音。')
    return data

def wav_audio(sample):
    data=sample.get('data','');mime=sample.get('mime_type') or sample.get('mimeType') or 'audio/wav'
    try:raw=base64.b64decode(data,validate=True)
    except Exception:raise HTTPException(502,'声音样例编码无效。') from None
    if not raw:raise HTTPException(502,'服务未返回试听音频。')
    if mime.lower().startswith(('audio/l16','audio/pcm')):
        out=io.BytesIO()
        with wave.open(out,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(raw)
        raw=out.getvalue();mime='audio/wav'
    if not raw.startswith(b'RIFF'):raise HTTPException(502,'服务未返回有效 WAV，请重试查询声音。')
    return {'audio':base64.b64encode(raw).decode(),'mime':'audio/wav','bytes':len(raw)}

def recording(value,source=False):
    try:
        raw=base64.b64decode(value,validate=True)
        with wave.open(io.BytesIO(raw)) as f:
            if (f.getnchannels(),f.getsampwidth(),f.getframerate())!=(1,2,24000):raise ValueError()
            duration=f.getnframes()/24000
        if source and duration<60:raise ValueError()
        if duration>(180 if source else 90) or not duration:raise ValueError()
    except Exception:raise HTTPException(400,'复制声音需本人录制的 24 kHz、单声道、16-bit PCM WAV；参考 60–180 秒，授权声明最多 90 秒。') from None
    return {'mimeType':'audio/wav','data':value}

def create_body(r,request):
    v={'displayName':prefix(request)+r.name.strip(),'type':'VOICE_TYPE_PROMPTED'}
    if not r.name.strip():raise HTTPException(400,'请填写声音名称。')
    if r.mode=='replicate':
        if not r.adult_owner_consent:raise HTTPException(400,'请确认你是录音中的成年声音所有者，并提供本人逐字朗读的官方授权声明。')
        v['type']='VOICE_TYPE_REPLICATED';v['replicated']={'sourceAudio':recording(r.source_audio,True),'consentAudio':recording(r.consent_audio)}
    else:
        if not r.description.strip():raise HTTPException(400,'请描述原创声音或希望调整的声音特征。')
        v['prompted']={'input':r.description.strip()}
        if r.mode=='remix':
            voice_id(r.base_voice)
            if r.base_voice.startswith('voice_'):owned(r.base_voice,request)
            v['prompted']['baseVoice']=r.base_voice
        if r.language:
            if not re.fullmatch('[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*',r.language):raise HTTPException(400,'语言代码格式无效。')
            v['languageCode']=r.language
    return {'store':True,'voice':v}

@router.get('/session')
def session(request:Request,response:Response):
    token=request.cookies.get(COOKIE,'')
    if not re.fullmatch('[a-f0-9]{64}',token):token=secrets.token_hex(32)
    response.set_cookie(COOKIE,token,httponly=True,secure=request.url.scheme=='https',samesite='strict',max_age=31536000)
    return {'configured':bool(os.getenv('GOOGLE_CLOUD_PROJECT')),'location':'global','stage':'Preview'}

@router.get('')
def listing(request:Request,source:str='prebuilt',search:str='',page_token:str=''):
    if source not in {'prebuilt','mine'} or len(search)>200 or len(page_token)>2000:raise HTTPException(400,'筛选条件无效。')
    params={'pageSize':50,'type':['prompted','replicated'] if source=='mine' else ['prebuilt']}
    if page_token:params['pageToken']=page_token
    if search:params['search']=search
    data=cloud('GET',params=params);items=[]
    for item in data.get('voices',[]):
        name=item.get('display_name') or item.get('displayName') or item['id']
        if source=='mine':
            if not name.startswith(prefix(request)):continue
            name=name[len(prefix(request)):]
        items.append({'id':item['id'],'name':name,'type':item.get('type',''),'description':item.get('description',''),
                      'language':item.get('language_code') or item.get('languageCode',''),'gender':item.get('gender','')})
    return {'voices':items,'next_page_token':data.get('next_page_token') or data.get('nextPageToken','')}

@router.post('/preview')
def preview(r:VoiceCreate,request:Request):
    body=create_body(r,request)
    if r.mode=='replicate':
        for audio in body['voice']['replicated'].values():audio['data']='<本人授权录音已省略>'
    return {'api':'Voices API v1beta1 / global','request':body}

@router.post('')
def create(r:VoiceCreate,request:Request):
    body=create_body(r,request)
    if not lock.acquire(False):raise HTTPException(409,'已有声音任务运行中，请稍后再试。')
    try:data=cloud('POST',body=body)
    finally:lock.release()
    return {'id':data.get('id'),**wav_audio(data.get('sample_audio') or data.get('sampleAudio') or {})}

@router.delete('/{value}')
def delete(value:str,request:Request):
    owned(value,request);cloud('DELETE','/'+voice_id(value));return {'deleted':True}

@router.post('/speak')
def speak(r:VoiceSpeech,request:Request):
    voice_id(r.voice)
    if r.voice.startswith('voice_'):owned(r.voice,request)
    if not r.text.strip():raise HTTPException(400,'请填写试听台词。')
    body={'contents':[{'role':'user','parts':[{'text':r.text,'speechMetadata':{'style':r.style}}]}],
          'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'voice':r.voice}}}}
    if not lock.acquire(False):raise HTTPException(409,'已有声音任务运行中，请稍后再试。')
    try:data=cloud('POST',body=body,speech_model=r.model)
    finally:lock.release()
    for candidate in data.get('candidates',[]):
        for part in candidate.get('content',{}).get('parts',[]):
            inline=part.get('inlineData') or part.get('inline_data')
            if inline:return wav_audio(inline)
    raise HTTPException(502,'没有返回可播放的语音。')
