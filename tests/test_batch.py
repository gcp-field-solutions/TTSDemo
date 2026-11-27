from __future__ import annotations

from pathlib import Path

from batch_demo import inlined_requests, load_job


def test_load_inline_batch_json():
    job = load_job(Path(__file__).resolve().parents[1] / 'examples/batch.json')
    assert job['model'] == 'gemini-3.8-flash-tts'
    requests = inlined_requests(job)
    assert len(requests) == 2
    assert requests[0]['config']['response_modalities'] == ['AUDIO']
    assert requests[0]['config']['speech_config']['voice_config']['voice'] == 'Kore'
    assert requests[1]['contents'][0]['parts'][0]['text'] == 'Hello, this is the second batch sample.'
    assert 'speech_metadata' in requests[1]['contents'][0]['parts'][0]
