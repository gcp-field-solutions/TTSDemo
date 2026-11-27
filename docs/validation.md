# 更新验证记录

核查日期：2026-11-27。只记录实际执行的检查；本文件不保存项目编号、服务账号邮箱、凭据或私人台词。

## 本地候选

- Python 3.14，google-genai 2.34.0，google-cloud-texttospeech 2.37.0。
- `python -m pytest -q`：145 项通过。包含全部 90 条场景的请求校验、新版入口/双人组合、真实 SDK 经 MockTransport 的序列化与 WAV/PCM 解析、Interactions 截断拒绝，以及原有路由/重试/SSML 检查。
- `node --test tests/ui_state.test.mjs`：2 项通过。回归「双人 → 传统页 → 双人」请求与显示一致，以及任务执行期间保持工作台归属、允许查文档、完成后恢复引擎导航。
- `node --check static/app.js`、`git diff --check` 通过。
- Chrome 实际检查 3.8 / Flash-Lite 双人预览、Cloud 列表排除 3.8、Gemini API 自动选 Interactions、标签随模型切换、390px 窄屏布局；Chirp / WaveNet / Neural2 / Standard / Studio 五个传统页预览全部成功。
- 实际复现并修复切页后双人按钮与请求 mode 不一致的问题；修复后同序列返回 4 个带 speaker 元数据的独立回合。
- 官方 HTML 解析刷新为 462 个传统声音、53 个 Chirp locale；这是文档快照，不能代替账号/区域可用性查询。
- 指定云项目上的真实合成成功（部署者身份，非模拟）：3.8 Flash 单人 167,040 PCM 字节 / 3.48 秒；Flash 双人 113,280 字节 / 2.36 秒；Flash-Lite 双人 120,960 字节 / 2.52 秒；Flash-Lite 流式 31 个音频块、111,360 字节 / 2.32 秒。运行账号验收见下。

## 交付与未验证项

Cloud Run 目标为用户确认的独立 TTS 服务，沿用 IAP、专属运行身份与已有资源边界。

- 构建成功；部署源码提交为 `1f5417907408c532da915f74782930be32667afb`。
- 上线 revision：`tts-demo-models-20261127-1f54179`，已承接 100% 正式流量；旧 revision `tts-demo-00002-g8d` 保留用于回退。
- 镜像摘要：`sha256:ca8c2fe757793ea594324eb682a12dae3a0feba72e6cc482ff49be2c7616ca8c`。
- 候选标签域名被既有 IAP 允许域名规则拒绝（错误 53），未放宽访问策略；使用已允许的正式域名登录并验收。由旧 Buildpacks 切换显式 Dockerfile 时，首次部署按 gcloud 要求清除旧 base-image 设置。
- 通过正式 IAP 页面、Cloud Run 实际运行账号完成 3.8 Flash 单人合成：6.36 秒 / 298.1 KB；浏览器播放器 readyState=4、无解码错误、播放时间推进；下载文件实际存在，305,324 字节，单声道、24kHz、16-bit、6.36 秒。
- 正式页面完成 3.8 Flash-Lite 双人流式：首音 0.66 秒，总耗时 1.11 秒，音频 2.84 秒；生成期间打开官方资料再返回，双人选项和输入保留，最终播放器可解析。以上耗时为单次观测，不是性能保证。
- 正式页面完成 Cloud TTS `gemini-2.5-flash-tts` 单人非流式：4.37 秒音频；Chirp 3 HD 流式并设置 speaking_rate：2.98 秒音频，首音 0.18 秒；均为实际运行账号调用，页面无控制台错误。

未提交收费 Batch 任务；Developer API Key 路径通过模拟验证，未做真实 Key 联调。未接入自定义声音/参考音频，也未声称验证其音质或授权流程。未穷尽无限种文本、模型/语言/声音组合；生成完成仍需人工核对读法与完整性。
