# Gemini 声音实验室

## 演示入口与任务状态

![能力总览与模型选择](docs/demo-overview.jpg)

首页现在先展示能力总览、模型选择与边界；点「开始测试」进入现有工作台。内部模型、声音库和转写入口均在当前标签切换，高级参数与详细说明按需展开。

- 顶栏「消息」显示当前任务与真实阶段；自然完成或失败后，按钮、状态卡与结果自动更新，无需点击查看结果。
- 「新测试」重置当前工作区，不自动带入旧结果，也不删除云端声音或历史后台任务。文字草稿仅在本标签会话中恢复，不保存上传文件、录音或声音复制授权勾选。
- 普通生成/短音频识别依赖当前页面连接，结果临时保留，请下载或导出。停止接收不表示云端已取消；运行时可读总览和文档，切换模型前需完成或停止接收。

体验与数据契约及本次验证范围见 [Demo 体验记录](docs/demo-experience.md)。


模型 GA/Preview 状态、官方下架日期与迁移建议：[生命周期核查表](docs/model-lifecycle.md)。运行中的 Demo 顶栏可打开“模型状态与下架”(`/models`)。核查日期：2026-12-18。

中文 Web Demo：用 Gemini-TTS 演示表演、双人对话与流式语音；用 Chirp 3 HD、WaveNet、Neural2、Standard、Studio 对照 Cloud Text-to-Speech 的能力。前端无需 Node.js，服务端使用官方 Python SDK。

模型与接口核查：**2026-12-18**。声音表另有独立核查日期，见 `voice_assets/cloud_voices.json`。本项目不是 Google 官方产品。[学习指南](learning_guide.md) · [官方资料与生命周期](docs/official_sources.md)

## 模型与入口：先选对接口

| 入口 | 推荐模型 | 协议与身份 | 边界 |
| --- | --- | --- | --- |
| Agent Platform / Vertex（默认） | `gemini-3.8-flash-tts` / `gemini-3.8-flash-lite-tts`，均 GA | google-genai，GenerateContent，ADC | 模型 location 为 global / us / eu；与 Cloud Run 区域独立 |
| Gemini API | 同上，均 GA | google-genai，Interactions v1beta，服务端 API Key | 工作台自动选择 Interactions |
| Cloud TTS · Gemini | `gemini-2.5-flash-tts` / `gemini-2.5-pro-tts`，GA | google-cloud-texttospeech，ADC | **不支持 3.8**；3.1 / 2.5 Lite 仍为 Preview |
| 传统 Cloud TTS | Chirp 3 HD / WaveNet / Neural2 / Standard / Studio | google-cloud-texttospeech，ADC | 单独分页，按声音名、语言和 SSML 控制 |

Gemini API 的旧 2.5 / 3.1 TTS Preview 已弃用，官方生命周期表列出的最早停用日期为 **2027-01-30**。工作台保留兼容选项并明确标注，不作为默认。**不能把 Gemini API 的停用日期套用于 Cloud TTS / Agent Platform。** 各入口的模型列表不能互换；不会自动换服务商或降级模型。

3.8 的正文是原文台词，表演指令通过 `speech_metadata.style` 发送；双人每个回合独立发送，并带 `speech_metadata.speaker`。3.8 Flash-Lite **同样支持双人**，只有旧 2.5 Flash-Lite 被本 Demo 限定单人。发声/停顿用 `<laugh>`、`<sigh>`、`<short pause>`；持续低语、激动、语速等写在表演框。旧版仍用方括号标签和 TRANSCRIPT 提示分隔。

非流式 3.8 默认返回完整 WAV；流式默认返回 raw PCM。服务端校验并统一为单声道 24kHz PCM16，浏览器最后封装一次 WAV，避免双重 WAV 头和长文拼接噪声。

## 本地运行

需要 Python 3.10+、Google Cloud CLI、启用账单及对应 API 的项目。已使用 Python 3.14 验证本地逻辑。集成版本见 `requirements.txt`（google-genai 2.34.0、google-cloud-texttospeech 2.37.0）。

```bash
git clone https://github.com/jayson-sheyue/TTSDemo.git
cd TTSDemo
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
gcloud auth application-default login
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
cp .env.example .env
```

在 `.env` 配置：

```dotenv
GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
GOOGLE_CLOUD_LOCATION=global
TEXT_MODEL=gemini-3.8-flash
CLOUD_TTS_ENDPOINT=texttospeech.googleapis.com
```

```bash
.venv/bin/python -m uvicorn app:app --host 127.0.0.1 --port 8001
```

打开 [本地工作台](http://127.0.0.1:8001)。点「入门 · 第一段中文」→「预览请求」→「生成语音」。预览免费且无需凭据；生成会真实调用对应服务并可能计费。ADC、项目、IAM 或配额缺失时明确报错，没有模拟声音兜底。只有 Gemini API 入口需要服务端 `GEMINI_API_KEY`。环境变量优先于 `.env`，修改后重启。

Windows 使用 `py -m venv .venv`，后续把 `.venv/bin/python` 换成 `.venv\Scripts\python.exe`，复制配置用 `Copy-Item .env.example .env`。

## 功能与使用

- 顶栏六个引擎工作台；`sample_assets` 内约 90 条场景按引擎过滤。「女声也可以凶」演示先选声再写表演，提示词控制并不确定。
- Gemini：单人/双人、30 个预置声音、表演指令、标签、文本导入、独立文字模型写稿、请求预览与配置导出。
- 女声/男声来自声音表分类，**没有 gender 字段**；少年 / 壮年 / 老年不是官方枚举。Leda / Gacrux 的 Youthful / Mature 是声音风格。
- 3.8 扩展声库和声音设计/混音/复刻已接入独立 `/voices` 工作台（自定义声为 Preview）。不再将未接入写成 API 不支持。
- 传统声音：按语言筛选完整文档快照；SSML、语速及支持的音高/设备补偿；Chirp SSML 仅同步子集，pitch 不发送。Studio 双人是 Experimental，网页仅单人。
- 各引擎支持长文分段，预览显示请求数；分段是逐次请求，可能增加费用与接缝差异，不等同 Batch API。
- 流式接收、播放/停止、成品试听和下载。浏览器限制自动播放时可点成品播放器。Cloud MP3 / OGG 仅非流式、非分段；其余下载 WAV。
- 产品内「官方资料」及每个引擎底部有带解读的官方链接，外链新标签打开，保留演示上下文。

## 限制与数据

Demo 限制：每次最多 30,000 字符、20 段、100 MB 音频；每段默认 1,800 UTF-8 字节，可调 300–3,000。Cloud 正文最多 4,000 字节；风格最多 4,000 字节；正文加提示保守限制 8,000 字节。这些不是官方 token 计数器。单次上游调用超时 120 秒。只在首音之前对部分 500/502/503 自动重试一次；429 不自动刷请求。

双人每行使用 `Host:` / `Guest:`，两位必须各有台词；新版服务端移除角色前缀，转换为结构化回合。不要把导演说明混入台词。生成成功仍需核对漏字、发音、音质与接缝。

「停止」会停止浏览器接收与播放，已提交的上游请求可能继续并计费。一个进程一次只接受一个生成/写稿任务。音频结果不持久保存，刷新后不会自动恢复；请主动下载。文字草稿按本标签会话临时保留。Google 的日志与数据处理以所选服务条款为准，`store=False` 不能推导为服务端完全不保留。

## Cloud Run 部署与回退

对已有服务更新时，先读取当前配置与 IAM，沿用访问控制、秘密引用、资源限制和专属服务账号。不要使用默认 Compute Editor 身份或匿名无限制调用付费 API。公网演示需应用鉴权或前置访问控制，并限制实例/并发/请求量。新环境必须先确定访问方案。

仓库提供 `Dockerfile`、`Procfile` 与 `.gcloudignore`；容器读取平台 `PORT`，监听 `0.0.0.0`。本地仍默认只监听 loopback。源码上传排除 `.env`、凭据、虚拟环境、测试产物和本地登录状态。

```bash
# 已配置环境变量/秘密/身份的现有服务；先保存旧 revision 名（不导出秘密值）
gcloud run services describe "$SERVICE" --project "$PROJECT_ID" --region "$REGION" \
  --format='value(status.latestReadyRevisionName)'
# 部署候选但保留当前流量；验证后再切流量
gcloud run deploy "$SERVICE" --source . --project "$PROJECT_ID" --region "$REGION" \
  --no-traffic --tag candidate
gcloud run services update-traffic "$SERVICE" --project "$PROJECT_ID" --region "$REGION" \
  --to-revisions "$NEW_REVISION=100"
# 回退到记录的旧 revision
gcloud run services update-traffic "$SERVICE" --project "$PROJECT_ID" --region "$REGION" \
  --to-revisions "$OLD_REVISION=100"
```

`gcloud auth login` 用于部署；`gcloud auth application-default login` 用于本地 SDK，两者不同。Cloud Run 上使用附加服务账号的 ADC，无需上传 JSON 密钥。3.8 模型区域使用 global/us/eu；不要把服务运行区域 us-central1 直接填入模型 location。

## 检查与源码入口

```bash
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/python examples/quickstart.py  # 真实短句合成，可能计费
```

自动测试离线，覆盖 UTF-8 切分、模型/入口边界、新旧请求 schema、双人、WAV/PCM、错误及 Web 路由。它不能证明账号获权或线上音质；上线需对候选 revision 真实调用。具体证据见 [验证记录](docs/validation.md)。

核心文件：`catalog.py`（能力与生命周期）、`tts.py`（校验/适配/音频）、`app.py`（FastAPI）、`static/`（界面）、`sample_assets/`（样例）、`voice_assets/`（独立声音快照）。`/api/preview` 不收费；`/api/synthesize` 使用 NDJSON 事件 start → segment → audio → done/error；`/api/draft` 是独立收费文字模型请求。

## Batch API：异步批处理

`batch_demo.py` 的新任务默认使用 3.8 Flash GA，使用新版 `speech_metadata` 与 WAV 解析；查询、下载、取消也保留。官方 Gemini API 模型页列明 Batch 支持；Batch 目前使用 GenerateContent schema，与网页默认的 Interactions 路径分开。

此 inline 示例仅使用服务端 `GEMINI_API_KEY`，不能因配置了 Cloud 项目就把 inline 请求套到 Vertex Batch。大型云端任务请按对应官方 GCS/JSONL 指南接入。自动测试验证请求和响应处理，未自动提交真实收费 Batch。

```bash
.venv/bin/python batch_demo.py submit examples/batch.json
.venv/bin/python batch_demo.py status batches/JOB_ID
.venv/bin/python batch_demo.py download batches/JOB_ID
.venv/bin/python batch_demo.py cancel batches/JOB_ID
```

不会自动创建第二次任务或无限轮询。[官方 Batch 指南](https://ai.google.dev/gemini-api/docs/batch-api) · [3.8 模型支持表](https://ai.google.dev/gemini-api/docs/models/gemini-3.8-flash-tts)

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
