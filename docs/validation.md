# 更新验证记录

核查日期：2026-11-27。只记录实际执行的检查；本文件不保存项目编号、服务账号邮箱、凭据或私人台词。

## 本地候选

- Python 3.14，google-genai 2.34.0，google-cloud-texttospeech 2.37.0。
- `python -m pytest -q`：145 项通过。包含全部 90 条场景的请求校验、新版入口/双人组合、真实 SDK 经 MockTransport 的序列化与 WAV/PCM 解析、Interactions 截断拒绝，以及原有路由/重试/SSML 检查。
- `node --test tests/ui_state.test.mjs`：2 项通过。回归「双人 → 传统页 → 双人」请求与显示一致，以及任务执行期间保持工作台归属、允许查文档、完成后恢复引擎导航。
- `node --check static/app.js`、`git diff --check` 通过。
- Chrome 实际检查 3.8 / Flash-Lite 双人预览、Cloud 列表排除 3.8、Gemini API 自动选 Interactions、标签随模型切换、390px 窄屏布局。
- 实际复现并修复切页后双人按钮与请求 mode 不一致的问题；修复后同序列返回 4 个带 speaker 元数据的独立回合。
- 官方 HTML 解析刷新为 462 个传统声音、53 个 Chirp locale；这是文档快照，不能代替账号/区域可用性查询。
- 指定云项目上的真实 3.8 Flash 单人短句合成成功：167,040 PCM 字节、3.48 秒；不是模拟结果。此项使用部署者身份，运行账号仍需候选 revision 单独验收。

## 交付与未验证项

Cloud Run 目标为用户确认的独立 TTS 服务，沿用 IAP、专属运行身份与已有资源边界。候选部署后的真实链路结果另补记录。

未提交收费 Batch 任务；Developer API Key 路径通过模拟验证，未做真实 Key 联调。未接入自定义声音/参考音频，也未声称验证其音质或授权流程。未穷尽无限种文本、模型/语言/声音组合；生成完成仍需人工核对读法与完整性。
