"""Voices API boundary, independent of legacy Cloud TTS voice names."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class VoiceCreate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    mode: Literal['design','remix','replicate'] = 'design'
    name: str = Field(min_length=1,max_length=80)
    description: str = Field(default='',max_length=3000)
    base_voice: str = Field(default='',max_length=200)
    language: str = Field(default='',max_length=30)
    source_audio: str = Field(default='',max_length=12_000_000)
    consent_audio: str = Field(default='',max_length=6_000_000)
    adult_owner_consent: bool = False

class VoiceSpeech(BaseModel):
    model_config = ConfigDict(extra='forbid')
    voice: str = Field(min_length=1,max_length=200)
    text: str = Field(min_length=1,max_length=4000)
    style: str = Field(default='',max_length=1000)
    model: Literal['gemini-3.8-flash-tts','gemini-3.8-flash-lite-tts'] = 'gemini-3.8-flash-tts'
