# Gemini TTS 官方参考资料索引

模型、接口与生命周期核查：**2026-12-18**；传统声音表通过当前官方 HTML 独立刷新。只采用 Google 官方模型页、迁移指南与 SDK。页面之间存在差异时保留入口和日期，不根据搜索摘要宣布模型停用，不把一个入口的生命周期套到另一个入口。

## 本次必须知道的变化

| 结论 | 官方依据 | 在 Demo 的行为 |
| --- | --- | --- |
| 3.8 Flash TTS / Flash-Lite TTS GA，云端使用 Agent Platform API | [云端 3.8 总览](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/text-to-speech/overview) | ADC 默认选择 3.8 Flash；模型区域 global/us/eu |
| Cloud Text-to-Speech API 不提供 3.8 | [Cloud Gemini-TTS](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts) | Cloud 下拉只保留该接口的 2.5 / 3.1 模型 |
| 不能只替换模型字符串 | [云端迁移指南](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/text-to-speech/migration-guide) | 风格走 speech_metadata，双人逐回合，发声尖括号，非流式 WAV 解包 |
| Gemini API 3.8 使用 v1beta；主指南展示 Interactions，模型页也说明 GenerateContent schema | [3.8 模型页](https://ai.google.dev/gemini-api/docs/models/gemini-3.8-flash-tts)、[语音总指南](https://ai.google.dev/gemini-api/docs/speech-generation) | 网页默认 Interactions；云端 GenerateContent；SDK 2.34.0 |
| 旧 Gemini API 2.5 / 3.1 TTS Preview 已弃用，表中最早停用日期 2027-01-30 | [生命周期表](https://ai.google.dev/gemini-api/docs/deprecations) | 旧兼容选项标注弃用，不作默认；不声称 Cloud 2.5 GA 停用 |
| 3.8 Flash-Lite 也支持双人 | [云端 Flash-Lite 模型页](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-8-flash-lite-tts) | 双人校验不再按名称包含 lite 一刀切 |
| 扩展声库、设计/混音/复刻已存在；云端自定义声为 Preview | [声音选项](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/text-to-speech/overview#voice-options) | 声音工作室已接入扩展声库、设计、混音及本人授权复刻 |
| 3.8 Gemini API 模型支持 Batch，Batch 仍用 GenerateContent | [模型支持表](https://ai.google.dev/gemini-api/docs/models/gemini-3.8-flash-tts)、[Batch 指南](https://ai.google.dev/gemini-api/docs/batch-api) | CLI 默认 3.8，使用 Developer API inline；未把它混作 Vertex Batch |
| 旧写稿模型 2.5 Flash 有退役/自动路由计划 | [Gemini 生命周期表](https://ai.google.dev/gemini-api/docs/deprecations) | 独立写稿默认改为 3.8 Flash，可在设置覆盖 |

## Gemini 与 Agent Platform 接入

| 资料 | 它解答什么 |
| --- | --- |
| [云端 3.8 Flash TTS 模型页](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-8-flash-tts) | GA、GenerateContent、流式、global/us/eu、token 限制 |
| [云端 3.8 Flash-Lite TTS 模型页](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-8-flash-lite-tts) | 低延迟定位与支持矩阵，别套用旧 Lite 单人限制 |
| [Gemini API 语音生成](https://ai.google.dev/gemini-api/docs/speech-generation) | Interactions 的单人/双人、style 与瞬时发声标签、WAV/PCM |
| [Gemini API 3.8 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.8-flash-lite-tts) | Developer API 模型支持矩阵，不能以 Cloud 表替代 |
| [旧 GenerateContent 语音指南](https://ai.google.dev/gemini-api/docs/generate-content/speech-generation) | 旧版 compatibility 示例；不要复制长篇 prompt 到 3.8 正文 |
| [旧 3.1 Preview 模型页](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-tts-preview) | 兼容参考；新接入优先 3.8 GA |
| [Interactions 概览](https://ai.google.dev/gemini-api/docs/interactions-overview) | 状态、流式事件与请求存储；本 Demo 显式 store=False |
| [Gen AI Python SDK](https://googleapis.github.io/python-genai/) | Client、类型、企业 ADC、v1beta、流式与 Batch |
| [SDK 源码](https://github.com/googleapis/python-genai) | 对照安装版本；本项目类型验证基于 2.34.0 |
| [SDK 更新记录](https://github.com/googleapis/python-genai/blob/main/CHANGELOG.md) | 升级字段和默认版本变化 |
| [Google 官方 TTS Cookbook](https://github.com/google-gemini/cookbook/blob/main/quickstarts/Get_started_TTS.ipynb) | Notebook；使用前核对其模型与请求格式是否更新 |
| [ADC 配置](https://docs.cloud.google.com/docs/authentication/provide-credentials-adc) | 本地登录与服务运行身份；不上传长期 JSON Key |
| [API Key](https://ai.google.dev/gemini-api/docs/api-key) | Developer API 的服务端凭据；浏览器不能取得主 Key |

## Cloud TTS 与传统声音

| 资料 | 对应能力与解读 |
| --- | --- |
| [Cloud Gemini-TTS](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts) | 2.5 Flash/Pro GA、3.1/Lite Preview；旧 prompt 和 multi_speaker_markup、区域与编码 |
| [声音全表](https://cloud.google.com/text-to-speech/docs/voices) | 会重定向至 list-voices-and-types；工作台按语言筛选快照，非账号探测 |
| [当前声音表规范入口](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types) | 声音家族、名称与性别；Chirp overview 和专题存在局部不同步 |
| [Chirp 3 HD 专题](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd) | 30 预置声、语言、SSML 同步子集、语速及流式说明；yue-HK/pa-IN 仍 Preview |
| [声音类型](https://docs.cloud.google.com/text-to-speech/docs/voice-types) | Studio 单人 GA / 双人 Experimental；Neural2、WaveNet、Standard 的定位 |
| [创建音频](https://cloud.google.com/text-to-speech/docs/create-audio) | 传统 text.synthesize 与 name/ssmlGender，不等于 Gemini 的参数 |
| [SSML](https://cloud.google.com/text-to-speech/docs/ssml) | say-as、break、phoneme、voice、lang；需按声音家族支持范围使用 |
| [AudioConfig](https://cloud.google.com/text-to-speech/docs/reference/rest/v1/AudioConfig) | speakingRate、pitch、volumeGainDb、effectsProfileId；字段存在不保证所有声音支持 |
| [设备补偿](https://cloud.google.com/text-to-speech/docs/audio-profiles) | 耳机、电话与扬声器均衡，不是换人 |
| [text.synthesize REST](https://docs.cloud.google.com/text-to-speech/docs/reference/rest/v1/text/synthesize) | 通用请求/响应 schema，Cloud 3.8 不可套用 |
| [Cloud Python SDK](https://docs.cloud.google.com/python/docs/reference/texttospeech/latest) | SynthesisInput、StreamingAudioConfig 等实际类型 |
| [Chirp Instant Custom Voice](https://docs.cloud.google.com/text-to-speech/docs/chirp3-instant-custom-voice) | 已停止接受新的访问申请；官方建议使用 Gemini 3.8 声音复刻，见声音工作室 |
| [长音频](https://cloud.google.com/text-to-speech/docs/create-audio-text-long-audio-synthesis) | 异步写 GCS，不同于工作台分段 |
| [双向流式](https://cloud.google.com/text-to-speech/docs/create-audio-text-streaming) | 边送文字边收音频；网页一次提交整段，再流式接收 |

## 成本、限制、生命周期

| 资料 | 用途 |
| --- | --- |
| [Gemini API 定价](https://ai.google.dev/gemini-api/docs/pricing) | 按所选模型/服务/日期/标准或 Batch 核对，不固化短期促销价 |
| [云端模型定价](https://cloud.google.com/vertex-ai/generative-ai/pricing) | ADC 云端模型的 token 价，不套用 Developer API 价 |
| [Cloud TTS 定价](https://cloud.google.com/text-to-speech/pricing) | 传统字符计费与 Gemini token 计费分别核对 |
| [Gemini 限流](https://ai.google.dev/gemini-api/docs/rate-limits) | 项目实际配额与 429 |
| [Cloud TTS 配额](https://docs.cloud.google.com/text-to-speech/quotas) | 内容字节限制、并发与频率 |
| [Gemini API 更新记录](https://ai.google.dev/gemini-api/docs/changelog) | 新模型、弃用与行为变更 |
| [Gemini API 生命周期](https://ai.google.dev/gemini-api/docs/deprecations) | 最早停用日期；不能用搜索摘要中的日期覆盖当前表格 |
| [Cloud TTS 更新记录](https://docs.cloud.google.com/text-to-speech/docs/release-notes) | 传统声音与 Cloud 旧模型的变更；不要代替 Agent Platform 新模型页 |
| [排错](https://ai.google.dev/gemini-api/docs/troubleshooting) | 400/401/403/404/429/5xx 分类 |
| [Cloud Run 身份](https://docs.cloud.google.com/run/docs/securing/service-identity) | 服务账号、ADC 与最小权限 |
| [Cloud Run 容器契约](https://docs.cloud.google.com/run/docs/container-contract) | PORT、启动和运行边界 |

## 相关路径与已知边界

[Live API](https://ai.google.dev/gemini-api/docs/live-api) 用于实时会话；[音频理解](https://ai.google.dev/gemini-api/docs/audio) 处理输入音频。它们与文本朗读不同，本 Demo 未把它们合并成一个接口。

官方页面可能对语言数量、发布日期和旧模型状态出现不同步。本 Demo 不承诺统一的“所有模型语言数”，以各入口实际语言表为准；2026-12-18 的当前生命周期表列最早 2027-01-30，不使用搜索摘要中的较早日期来断言服务已停用。GA 模型不代表所有附属声音 API 或 SDK API 版本都为 GA。

voices.list 才能查询当前项目/端点的声音可用性；文档快照不会探测账号。刷新快照脚本为 `scripts/refresh_voices.py`，解析数量异常时拒绝覆盖。维护时先查模型页、接口、迁移和生命周期，再更新测试、示例与 UI；真实联调和模拟测试分别记录于 `docs/validation.md`。

本轮模型阶段、退役日期及平台边界见 [模型生命周期核查表](model-lifecycle.md)（2026-12-18）。

## 新增：声音库与原创声音工作台（2026-12-18）

顶栏「声音库与设计」进入 `/voices`，沿用服务端 ADC 与 global，无新增 API Key。

| 新能力 | 操作 | 状态与边界 |
| --- | --- | --- |
| 扩展声库 | 搜索、分页 → 选声音 → 用自定义台词朗读 | 30 预置与 2000+ 扩展声音；使用 3.8 Flash / Flash-Lite GA |
| 声音设计 | 输入原创声音特征 → 预览 → 创建 | Voices API Preview，返回持久 voice_ ID 和可下载试听 WAV |
| 声音混音 | 选基础声音 → 以它为基础混音 → 描述变化 | Preview；创建新声音，基础声音保留 |
| 本人声音复制 | 本人成年声音参考 + 官方授权声明录音 → 明确同意 → 创建 | Preview；WAV/24 kHz/mono/PCM16，参考 60–180 秒、授权最多 90 秒；云端校验声明 |
| 管理与复用 | 切「本浏览器创建的声音」→ 朗读、再混音或确认删除 | 按 HttpOnly Cookie 工作台过滤；自定义声仅 global，官方最长保存至最后合成后 365 天 |

基础模型 GA 不代表声音设计/混音/复制 GA。复制链路有真实录音与授权前提，本次没有采集或伪造任何真实人物授权录音，未声称完成真人复刻验收。旧 Chirp 3 Instant Custom Voice 已停止新访问申请，官方建议使用 Gemini 3.8 声音复制，本次按此新路径接入。原来的朗读、双人、流式、长文工作台保留；新声音管理页提供单声自定义台词试听。

所有付费创建均不自动重试；创建通信中断先刷新我的声音。试听支持暂停、保存 WAV，刷新后的云端声音可继续使用；清理浏览器 Cookie 会失去此工作台的管理入口，仍可由项目管理员通过官方工具管理。不会把整个项目其他用户的自定义声音显示到本工作台。

官方资料：[声音选项与扩展声库](https://docs.cloud.google.com/gemini/platform/models/text-to-speech)、[设计](https://docs.cloud.google.com/gemini/platform/models/text-to-speech/voice-design)、[混音](https://docs.cloud.google.com/gemini/platform/models/text-to-speech/voice-remixing)、[本人声音复制与授权声明](https://docs.cloud.google.com/gemini/platform/models/text-to-speech/voice-replication)。产品内 `/voices#guide` 有分组解读。
