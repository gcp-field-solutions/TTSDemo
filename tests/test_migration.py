"""3.8 contract regressions: actual SDK serialization, audio, provider isolation."""
import base64
import io
import json
import wave
from types import SimpleNamespace as NS

import httpx
import pytest
from google import genai
from google.oauth2.credentials import Credentials
from google.genai import types

from catalog import MODELS, MODEL_LABELS, MODERN_MODELS, WORKSPACES
from samples import load_samples
from tts import Request, UserError, decode_audio, generate_genai, modern_payload, plan, wav_bytes


@pytest.mark.parametrize('model', MODERN_MODELS)
@pytest.mark.parametrize('mode', ['single', 'dialogue'])
@pytest.mark.parametrize('provider,api', [('vertex', 'generate'), ('gemini', 'generate'), ('gemini', 'interactions')])
def test_modern_provider_contract(model, mode, provider, api):
    text = 'Host: 你好。\nGuest: <sigh> 真好。' if mode == 'dialogue' else '你好。'
    request = Request(provider=provider, api=api, model=model, mode=mode, text=text, style='curious', stream=True)
    plan(request)
    payload = modern_payload(request, text)
    if api == 'interactions':
        parts = payload['input'][0]['content']
        assert parts[0]['annotations'][0]['style'].startswith('curious')
        assert payload['store'] is False
        if mode == 'dialogue':
            assert payload['generation_config']['speech_config']['speakers'][1]['voice'] == 'Puck'
            assert parts[1]['annotations'][0]['speaker'] == 'Guest'
    else:
        parts = payload['contents'][0]['parts']
        # SDK must accept new metadata instead of dropping it.
        parsed = types.Content.model_validate(payload['contents'][0])
        assert parsed.parts[0].speech_metadata.style.startswith('curious')
        if mode == 'dialogue': assert parts[1]['speech_metadata']['speaker'] == 'Guest'
    assert parts[0]['text'] == ('你好。')
    assert all('TRANSCRIPT:' not in part['text'] and 'Host:' not in part['text'] and 'curious' not in part['text'] for part in parts)


def test_provider_lifecycle_is_not_shared():
    assert not set(MODERN_MODELS) & set(MODELS['cloud'])
    assert '已弃用' in MODEL_LABELS['gemini']['gemini-3.1-flash-tts-preview']
    assert '已弃用' not in MODEL_LABELS['cloud']['gemini-3.1-flash-tts-preview']
    with pytest.raises(UserError, match='入口'):
        plan(Request(provider='cloud', text='你好', language='cmn-CN'))


@pytest.mark.parametrize('stream', [False, True])
def test_sdk_serializes_enterprise_metadata_and_audio(monkeypatch, stream):
    pcm = b'\x01\x02' * 32
    def handler(request):
        assert request.url.host == 'aiplatform.googleapis.com'
        assert request.url.path.endswith(':streamGenerateContent' if stream else ':generateContent')
        body = json.loads(request.content)
        assert body['contents'][0]['parts'][0]['speechMetadata']['style'] == 'curious; 自然'
        assert body['contents'][0]['parts'][0]['text'] == 'Hi'
        assert body['generationConfig']['speechConfig']['voiceConfig']['voice'] == 'Kore'
        reply = {'candidates': [{'content': {'role': 'model', 'parts': [{'inlineData': {
            'mimeType': 'audio/l16;rate=24000' if stream else 'audio/wav',
            'data': base64.b64encode(pcm if stream else wav_bytes(pcm)).decode()}}]}, 'finishReason': 'STOP'}]}
        if stream:
            return httpx.Response(200, text='data: '+json.dumps(reply)+'\n\n', headers={'Content-Type':'text/event-stream'})
        return httpx.Response(200, json=reply)
    def client(_provider, *, modern):
        assert modern is True
        return genai.Client(enterprise=True, project='test-project', location='global', credentials=Credentials(token='test-token-placeholder'),
                            http_options=types.HttpOptions(httpx_client=httpx.Client(transport=httpx.MockTransport(handler))))
    monkeypatch.setattr('tts.genai_client', client)
    assert b''.join(generate_genai(Request(text='Hi', style='curious', stream=stream), 'Hi')) == pcm


def test_wav_unwrap_once_and_reject_incompatible_audio():
    pcm = b'\x01\x02'*20
    assert decode_audio(wav_bytes(pcm), 'audio/wav') == pcm
    assert decode_audio(pcm, 'audio/l16;rate=24000') == pcm
    with pytest.raises(UserError, match='不完整'):
        decode_audio(wav_bytes(pcm)[:-2], 'audio/wav')
    with pytest.raises(UserError, match='编码'):
        decode_audio(b'ID3', 'audio/mpeg')
    wrong = io.BytesIO()
    with wave.open(wrong, 'wb') as audio:
        audio.setnchannels(2); audio.setsampwidth(2); audio.setframerate(48000); audio.writeframes(pcm)
    with pytest.raises(UserError, match='24kHz'):
        decode_audio(wrong.getvalue(), 'audio/wav')


@pytest.mark.parametrize('stream,completed', [(False,True),(True,True),(True,False)])
def test_interactions_wav_stream_and_truncation(monkeypatch, stream, completed):
    pcm = b'\x01\x02'*20
    class Client:
        def __enter__(self): return self
        def __exit__(self,*args): pass
        @property
        def interactions(self): return self
        def create(self, **kwargs):
            assert kwargs['input'][0]['content'][0]['text'] == '你好'
            assert kwargs['input'][0]['content'][0]['annotations'][0]['type'] == 'speech_metadata'
            assert kwargs['generation_config']['speech_config']['speakers'][1]['speaker'] == 'Guest'
            if not stream: return NS(output_audio=NS(data=base64.b64encode(wav_bytes(pcm)),mime_type='audio/wav'))
            events = [NS(event_type='step.delta',delta=NS(type='audio',data=base64.b64encode(pcm),mime_type='audio/l16'))]
            if completed: events.append(NS(event_type='interaction.completed'))
            return iter(events)
    monkeypatch.setattr('tts.genai_client', lambda *args,**kwargs: Client())
    request = Request(provider='gemini', api='interactions',mode='dialogue',text='Host: 你好\nGuest: 好',stream=stream)
    if completed:
        assert b''.join(generate_genai(request,request.text)) == pcm
    else:
        with pytest.raises(UserError, match='提前结束'):
            list(generate_genai(request,request.text))


@pytest.mark.parametrize('sample',load_samples(),ids=lambda item:item['id'])
def test_every_sample_passes_request_validation(sample):
    config = dict(sample['config'])
    if 'provider' not in config:
        spec = next(item for item in WORKSPACES if item['id'] == sample['engine'])
        config['provider'] = spec['provider']
    plan(Request(**config))
