# Model lifecycle / 模型生命周期 / モデルのライフサイクル

核查 / Checked: **2026-12-18**. [Demo 页面 / Open page](/models).

GA/Preview describes launch stage, independently of deprecation. “Not before” is a lower bound, not a promised shutdown date. “Unannounced” means no official date was found, never “will not retire”. Cloud and Developer API lifecycles differ. This is a dated documentation snapshot, not a live availability probe.

GA/Preview 与弃用状态分开记录；“不早于”并非确定关停日；“未公布”不等于永不下架。Cloud 与 Developer API 分开核对。此表是有日期的文档快照，不代表账号实测。

| Model | API | Stage | Status | Retirement | Replacement | Integrated | Notes / 官方依据 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `gemini-3.8-flash-tts` | Gemini platform / Vertex · ADC | GA | active | Unannounced / 未公布 | — | Yes | 默认推荐。模型 GA；声音设计、重混与复制仍为 Preview。Cloud TTS API 不支持 3.8。 [Source 1](https://docs.cloud.google.com/gemini/platform/models/text-to-speech) |
| `gemini-3.8-flash-tts` | Gemini Developer API · API Key | GA | active | Unannounced / 未公布 | — | Yes | 独立生命周期；不能把 Developer API 日期套给 Cloud。 [Source 1](https://ai.google.dev/gemini-api/docs/deprecations) |
| `gemini-3.8-flash-lite-tts` | Gemini platform / Vertex · ADC | GA | active | Unannounced / 未公布 | — | Yes | 默认推荐。模型 GA；声音设计、重混与复制仍为 Preview。Cloud TTS API 不支持 3.8。 [Source 1](https://docs.cloud.google.com/gemini/platform/models/text-to-speech) |
| `gemini-3.8-flash-lite-tts` | Gemini Developer API · API Key | GA | active | Unannounced / 未公布 | — | Yes | 独立生命周期；不能把 Developer API 日期套给 Cloud。 [Source 1](https://ai.google.dev/gemini-api/docs/deprecations) |
| `gemini-3.1-flash-tts-preview` | Gemini Developer API · API Key | Preview | deprecated | ≥ 2027-01-30 | gemini-3.8-flash-tts / gemini-3.8-flash-lite-tts | Yes | 官方表列最早可能停用日期，不代表当天已关闭。建议主动迁移。 [Source 1](https://ai.google.dev/gemini-api/docs/deprecations) |
| `gemini-2.5-flash-preview-tts` | Gemini Developer API · API Key | Preview | deprecated | ≥ 2027-01-30 | gemini-3.8-flash-tts / gemini-3.8-flash-lite-tts | Yes | 官方表列最早可能停用日期，不代表当天已关闭。建议主动迁移。 [Source 1](https://ai.google.dev/gemini-api/docs/deprecations) |
| `gemini-2.5-pro-preview-tts` | Gemini Developer API · API Key | Preview | deprecated | ≥ 2027-01-30 | gemini-3.8-flash-tts / gemini-3.8-flash-lite-tts | Yes | 官方表列最早可能停用日期，不代表当天已关闭。建议主动迁移。 [Source 1](https://ai.google.dev/gemini-api/docs/deprecations) |
| `gemini-3.1-flash-tts-preview` | Cloud TTS / Vertex · ADC | Preview | deprecated | 2027-02-28 | gemini-3.8-flash-tts / gemini-3.8-flash-lite-tts | Yes | Cloud TTS 官方已公布退役日期。迁移 3.8 需要切换到 Gemini platform API。 [Source 1](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts) |
| `gemini-2.5-flash-lite-preview-tts` | Cloud TTS / Vertex · ADC | Preview | deprecated | 2027-01-28 | gemini-3.8-flash-tts / gemini-3.8-flash-lite-tts | Yes | Cloud TTS 官方已公布退役日期。迁移 3.8 需要切换到 Gemini platform API。 [Source 1](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts) |
| `gemini-2.5-flash-tts` | Cloud TTS / Vertex · ADC | GA | deprecated | 2027-06-15 | gemini-3.8-flash-tts / gemini-3.8-flash-lite-tts | Yes | Cloud TTS 官方已公布退役日期。迁移 3.8 需要切换到 Gemini platform API。 [Source 1](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts) |
| `gemini-2.5-pro-tts` | Cloud TTS / Vertex · ADC | GA | deprecated | 2027-06-15 | gemini-3.8-flash-tts / gemini-3.8-flash-lite-tts | Yes | Cloud TTS 官方已公布退役日期。迁移 3.8 需要切换到 Gemini platform API。 [Source 1](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts) |
| `chirp3-hd` | Cloud Text-to-Speech · voice family | GA | active | Unannounced / 未公布 | — | Yes | 声音家族，不是单个版本。具体 locale、声音和附属功能的发布阶段应分别核对。 [Source 1](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types) |
| `wavenet` | Cloud Text-to-Speech · voice family | GA | active | Unannounced / 未公布 | — | Yes | 声音家族，不是单个版本。具体 locale、声音和附属功能的发布阶段应分别核对。 [Source 1](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types) |
| `neural2` | Cloud Text-to-Speech · voice family | GA | active | Unannounced / 未公布 | — | Yes | 声音家族，不是单个版本。具体 locale、声音和附属功能的发布阶段应分别核对。 [Source 1](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types) |
| `standard` | Cloud Text-to-Speech · voice family | GA | active | Unannounced / 未公布 | — | Yes | 声音家族，不是单个版本。具体 locale、声音和附属功能的发布阶段应分别核对。 [Source 1](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types) |
| `studio` | Cloud Text-to-Speech · voice family | GA | active | Unannounced / 未公布 | — | Yes | 声音家族，不是单个版本。具体 locale、声音和附属功能的发布阶段应分别核对。 [Source 1](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types) |

## 本轮更新 / Updates

- 3.8 GA 的单人/双人、流式、结构化声音元数据已接入，保留现有实现。
- 修正 Developer API Preview 最早停用日期，并补齐 Cloud 3.1、2.5 Lite、Flash/Pro 的独立退役日期。
- 模型 GA 不代表 Voice Design / Remix / Replication 等附属功能 GA；账号和区域可用性需真实调用验证。

数据真源 / Source of truth: `static/model-lifecycle.json`; schema: `docs/model-lifecycle.schema.json`. Update JSON, this document and affected model labels together after checking official sources.
