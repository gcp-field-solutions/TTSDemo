# Gemini 与 Cloud TTS：从听到声音，到讲清能力

资料核查日期：2026-12-18。先按 [README](README.md) 启动；依据见 [官方资料](docs/official_sources.md)。这里区分“API 能力”“本 Demo 已接入”和“你的项目真实可用”，不把模型列表当成账号探测。

## 1. 第一次演示：三个样例

1. Gemini 页载入「入门 · 第一段中文」，确认是 **3.8 Flash TTS · GA**。点预览，观察正文和 `speech_metadata` 分开；点生成，等待结果，再试听与下载。
2. 只换 Kore / Puck，对照不同音色。女声/男声筛选只改角色 A；角色 B 独立选声。打开「女声也可以凶」，先选声再写表演，不用身份刻板描述替代声音选择。
3. 载入「双人播客」。编辑框仍用 `Host:` / `Guest:`，但预览里每个回合独立、角色在 `speech_metadata.speaker`，角色名不会作为正文发送。

3.8 非流式返回 WAV、流式返回 raw PCM。工作台负责解包、校验与最终 WAV 封装。开启流式比较首音到达时间，不要据此推断更便宜。停止后上游可能继续计费。不要把模拟测试通过称为已听到真实语音。

## 2. 能干什么

| 任务 | 推荐入口/操作 | 要核对的结果 |
| --- | --- | --- |
| 有声书、广告、复杂表演 | 3.8 Flash GA，表演框写语气/场景 | 台词完整、指令没念出来 |
| 高频朗读、低延迟助手链路 | 3.8 Flash-Lite GA | 首音、质量、配额与费用 |
| 两位角色 | 3.8 两款均支持；Cloud 2.5 Flash/Pro 也支持 | 两位各有台词，声线对应 |
| 发声与停顿 | 3.8 台词中 `<laugh>` / `<sigh>` / `<short pause>` | 发声标签效果；持续低语写 style |
| 旧模型对照 | 选旧版并看 Preview/弃用说明 | 旧标签与新标签不能照搬 |
| 多语言与混语 | 默认语言代码留空，明确语气/口音 | 不同语言正确发音，专有词核对 |
| Cloud Gemini 编码 | Cloud TTS 入口，非流式/非分段 | WAV / MP3 / OGG 下载 |
| 日期、电话、验证码 | WaveNet / Standard + SSML | `say-as` 和文本读法 |
| 精确停顿、IPA | 对应传统声音的 SSML 子集 | `break` / `phoneme`；Chirp 不是全部 SSML |
| 长文 | 勾选分段，先预览请求数 | 段间音色/音量/接缝、最后一句 |

传统页没有 Gemini 提示词演戏。各页样例、声库与控件按引擎过滤。Chirp 同步可用官方 SSML 子集，流式不可；同步和流式的 `speaking_rate` 按当前专题文档发送。AudioConfig.pitch 不套给 Chirp；WaveNet 的音高是半音，不是年龄。

## 3. 不能干什么，以及哪些只是网页未接入

- 不是 Live API：本 Demo 是写稿后合成，不是实时麦克风对话或原生音频理解。
- 少年/壮年/老年没有独立枚举。Leda 的 Youthful、Gacrux 的 Mature 是风格词。传统声音可换 A/B/C/D，不能声称 AudioConfig.pitch 是官方童声档。
- 30 个预置声是本 Demo 范围；3.8 另有扩展声库，声音设计、混音和声音克隆/复刻是 Preview。网页未接入参考音频、同意音频与自定义声管理，**不能说 Gemini API 完全不支持克隆**。
- 不保证逐字无误、标签每次成功、跨段声线绝对一致或随机生成可复现。下载后仍需核对完整性。
- 不保存持久历史、不跨刷新恢复任务；下载是保留作品的方式。
- 网页 Demo 故意没接：扩展/自定义声音、异步长音频写 GCS、Studio Experimental 双人和完整双向文本流。各能力官方入口在「入门指南」的范围表中。

## 4. 三个接口不能混用

| 项目 | Gemini API | Agent Platform / Vertex | Cloud TTS |
| --- | --- | --- | --- |
| 默认 3.8 模型 | Flash / Flash-Lite GA | Flash / Flash-Lite GA | 不提供 3.8 |
| 协议 | Interactions v1beta | GenerateContent | synthesize / streaming_synthesize |
| 鉴权 | 服务端 API Key | 服务端 ADC | 服务端 ADC |
| 3.8 区域 | 看 Gemini API 地区要求 | global / us / eu | 不适用 |
| 3.8 风格 | speech_metadata.style | 同左 | 旧版 prompt |
| 3.8 双人 | 逐条 content + speaker 元数据 | 逐回合 part + speaker 元数据 | 旧自由文本 / multi_speaker_markup |
| 旧 2.5 模型名 | 带 `-preview-tts` | 旧 Cloud 名称不带 preview（Lite 除外） | 2.5 Flash/Pro GA；Lite Preview |

Gemini API 旧 2.5 / 3.1 TTS Preview 已弃用，生命周期表最早停用日期 **2027-01-30**。这不等于 Cloud 2.5 GA 已被停用。界面默认是 3.8 GA，保留旧兼容选项并标注状态。3.1 与 Cloud 2.5 Lite 仍是 Preview。不要因列表出现就承诺账号/区域支持。

Cloud Run 部署区域与模型 location 不同。服务跑在 us-central1 时，3.8 模型仍需选 global/us/eu。Cloud TTS endpoint 也不同，不能把 aiplatform 域名填进 texttospeech 配置。

## 5. 声音、性别与年龄

| 分类 | 真实含义 | 怎么操作 |
| --- | --- | --- |
| 30 个预置短名 | 本 Demo 收录的基础声库 | 选 Kore / Puck 等 |
| 女声 / 男声 | 声音表元数据，不是年龄档 | 筛选选声，请求不发送 gender |
| 少年 / 壮年 / 老年 | 没有 age 枚举 | 选接近的预置风格；语气用简短描述 |
| 3.8 表演 | style 元数据影响每个回合 | 语气不要写进台词，不叠长篇声线锁定 prompt |
| 传统声线变化 | 不同 name 对应不同声音 | 换 A/B/C/D；AudioConfig.pitch 只是半音 |
| 3.8 自定义声音 | Preview API，网页未接 | 从官方资料了解同意音频与声音资源管理 |

旧版 prompt 使用 TRANSCRIPT 隔开指令和正文；新版不拼长篇导演说明到正文。预览是检查迁移是否正确最直接的入口。

## 6. 传统声音为什么还值得演示

Chirp 3 HD 是高保真 Cloud 语音，不是“被淘汰的 Gemini”。WaveNet、Neural2、Standard、Studio 是不同声音产品。选择它们的理由可以是 SSML、现有系统接口、按字符计费或业务读法要求，不能把所有声音都标成廉价替代。

先试 WaveNet「验证码与日期」，再对照 Gemini 的提示词方案；停顿/读法需要确定契约时先研究支持的 SSML。Chirp 文档总览与专题有不一致：本 Demo 以当前 Chirp 专题的同步子集、语速说明为依据，音高仍不发送。未支持的标签可能被忽略，不能把它当成确定成功。

中文、英文、日文混排：Gemini 默认自动识别；Chirp 用同步 SSML `<voice>` 切到对应 locale；WaveNet 日文汉字不要只套 `<lang>`，用日语 voice。传统声音必须使用正确的 locale 与 voice name。粤语/旁遮普的 Chirp locale 仍为 Preview。

## 7. 长度、成本与失败恢复

输入最多 30,000 字符、20 段；默认每段 1,800 UTF-8 字节。汉字常占 3 字节，字节与 token 不等价。3.8 模型页输入 8,192 / 输出 16,384 token，但 Demo 的保守字节限制会更早拒绝；不是精准 token 计数。

长文逐段合成不是 Batch API，也不是一次异步长音频任务。每段重复提交风格，可能增加费用与接缝变化。不要把预览的段数或音频时长直接当作账单。

401/403 查身份、IAM、启用 API 与账单；404 查模型与区域；400 查请求结构与 SDK；429 等配额恢复。短时上游 500/502/503 只在首音前重试一次。中途失败不把部分音频伪装成完整作品。

## 8. Batch API 与快速示例

`examples/quickstart.py` 是当前 3.8 Agent Platform + ADC 短句合成，用 `speech_metadata`，按真实响应校验音频再写 WAV，会调用收费 API。

`batch_demo.py` 新任务默认 3.8 Flash GA，使用 GenerateContent Batch schema；官方模型页列明 Batch 支持。网页默认使用 Interactions，与 Batch 分开。此工具只使用 Developer API Key 的 inline Batch，不把 Vertex Batch 混用。可提交、查询、下载、取消；真实收费 Batch 未在本轮自动提交。旧任务也可继续查询或取消。

## 9. 演示验收

1. 打开默认页面，确认 3.8 GA 和核查日期；预览里正文不含导演说明。
2. 单人、双人、Flash-Lite 双人、流式、长文分别检查；快速停止后能继续使用；听尾句。
3. 换到 Cloud TTS：模型列表没有 3.8；结构化双人只在双人非流式启用。
4. 传统六页按各自声音与语言试样例；MP3/OGG 导出为真实文件。
5. 打开官方资料再返回，输入仍在；手机窄屏可以操作模型、试听与下载。
6. 缺凭据/上游失败明确报错；自动测试只代表模拟链路，不代表真实账号验证。
