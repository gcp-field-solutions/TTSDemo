"""3.8 Flash TTS + Agent Platform ADC. One real, potentially billable short request.

Run from the repository: .venv/bin/python examples/quickstart.py
Official guide: https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/text-to-speech/overview
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv
from tts import Request, audio_chunks, plan, require_provider_auth, wav_bytes

load_dotenv(ROOT / '.env')

def main():
    request = Request(text='你好，欢迎来到声音实验室。', style='温暖、自然')
    plan(request)
    require_provider_auth(request.provider)
    pcm = b''.join(audio_chunks(request, request.text))
    output = ROOT / 'outputs' / 'quickstart.wav'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(wav_bytes(pcm))
    print(f'已写入 {output}（{request.model} · Kore）。请试听并核对。')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
