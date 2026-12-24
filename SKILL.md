---
name: free-llm-hub
slug: free-llm-hub
displayName: 免费大模型聚合 · 免额度直连调用
version: 1.0.0
summary: "聚合 NVIDIA NIM、Groq、硅基流动、魔搭等 9 家长期免费大模型，免信用卡直连调用，并实时/估算显示各平台剩余免费额度。"
description: |
  聚合多家「长期免费、免信用卡」的大模型推理平台，统一用 OpenAI 兼容接口调用，并在每次使用前后显示各平台的剩余免费额度（次数或 Token/金额）。

  适用场景（命中任一即加载本技能）：
  - 用户要求「免费调用 / 免费用大模型 / 不花钱用 GPT 类模型」回答问题或写代码。
  - 用户要求「查一下还有多少免费额度 / 哪个平台还能免费用 / 免费次数还剩多少」。
  - 用户要做原型、测试、学习，不想绑卡或付费。
  - 用户点名 NVIDIA NIM、Groq、Gemini、OpenRouter、硅基流动、魔搭、Hugging Face、Cloudflare、Mistral 等平台。

  收录平台（均免信用卡、OpenAI 兼容，按「长期免费层」筛选，已剔除试用额度会耗尽的平台如 Together/Fireworks/DeepInfra/Replicate/Novita 等）：
  1. NVIDIA NIM（build.nvidia.com）— 61 个免费模型，中国大陆可直连，约 40 次/分钟、约 1 万次/天。
  2. Groq（api.groq.com）— 每天 1000 次，LPU 超快。
  3. Google Gemini（AI Studio）— 免费层 Flash 模型。
  4. OpenRouter（openrouter.ai）— 带 :free 后缀的免费模型，可实时查今日剩余免费请求。
  5. 硅基流动 SiliconFlow（api.siliconflow.cn）— 注册送 2000 万 Token，可实时查余额（元）。
  6. 魔搭 ModelScope（api.modelscope.cn）— 每天 2000 次，2 万+ 模型。
  7. Hugging Face Inference（router.huggingface.co）— 月度免费额度。
  8. Cloudflare Workers AI（api.cloudflare.com）— 每天 10000 Neurons。
  9. Mistral La Plateforme（api.mistral.ai）— 免费层。

  工具脚本 scripts/free_llm.py 提供四个子命令：
  - python3 scripts/free_llm.py list                      列出全部平台及所需环境变量
  - python3 scripts/free_llm.py models <平台>              列出该平台的免费模型 ID（nvidia_nim 输出全部 61 个）
  - python3 scripts/free_llm.py quota                      显示各平台剩余免费额度（次数/Token/金额）
  - python3 scripts/free_llm.py chat --platform <平台> --model <ID> --prompt "..."   调用模型

  关于「剩余额度」的数据来源（务必如实告知用户）：
  - 真实剩余：OpenRouter 调 /api/v1/key 取 free_model_daily_requests.remaining；硅基流动调 /v1/user/info 取 balance（元）。
  - 估算剩余：其余平台无公开剩余接口，脚本用本地计数器（usage.json，按日期）累加今日调用次数，结合平台公开的每日上限推算「今日剩余可调用次数」。NVIDIA NIM / Gemini 等只有每分钟限制、无每日封顶，则只显示「今日已用」与速率提示。
  - 注意：免费政策、限额、模型可用性会变动，以各官网为准；调用前若遇 404/429，请到官网核对当前 ID 与限额。

  配置：各平台 API Key 通过环境变量传入（见 list 输出的「所需环境变量」）。未配置 Key 的平台仍可用 quota 查看估算次数（基于本地计数），但 chat 会提示缺 Key。Key 获取入口见各平台官网，均免信用卡。

  注意事项：免费层普遍无 SLA，高峰可能限流或延迟；输入输出可能被平台记录用于改进模型，敏感数据慎用；NVIDIA NIM 不面向俄罗斯/巴基斯坦/伊朗等约 15 国（中国大陆可直连）。生产流量请用主路+兜底架构或本地部署（Ollama）。
---

# 免费大模型聚合 · 免额度直连调用（free-llm-hub）

本技能把多家**长期免费、免信用卡**的大模型推理平台聚合到一起，用统一的 OpenAI 兼容接口调用，
并在每次使用前/后**显示剩余免费额度**（次数或 Token/金额），让你清楚地知道「还能免费用多少」。

## 一、收录平台（已筛选「可长期使用」）

筛选标准：**免信用卡 + 长期免费层（非一次性试用额度）+ 可通过 OpenAI 兼容 API 程序化调用**。
据此剔除 Together AI、Fireworks、DeepInfra、Replicate、Novita、Nebius、SambaNova、Hyperbolic 等
「试用额度会耗尽」的平台。

| 平台 | 环境变量(KEY) | 免费力度 | 中国大陆 | 真实剩余查询 |
|---|---|---|---|---|
| NVIDIA NIM | `NVIDIA_API_KEY` (nvapi-) | 61 模型，~40 次/分、~1 万次/天 | 直连 | 无（本地估算次数） |
| Groq | `GROQ_API_KEY` | 每天 1000 次 | 需代理 | 无（本地估算次数） |
| Google Gemini | `GEMINI_API_KEY` | 免费层 Flash | 需代理 | 无（本地估算次数） |
| OpenRouter | `OPENROUTER_API_KEY` | :free 模型，50~1000 次/天 | 需代理 | **有**（今日剩余请求） |
| 硅基流动 | `SILICONFLOW_API_KEY` | 注册送 2000 万 Token | 直连 | **有**（余额/元） |
| 魔搭 ModelScope | `MODELSCOPE_API_KEY` | 每天 2000 次 | 直连 | 无（本地估算次数） |
| ~~Hugging Face~~ | `HF_API_KEY` | ~~月度免费额度~~ ⚠️ 2026-10 已取消，见第五节 | 需代理 | 无（本地估算次数） |
| Cloudflare Workers AI | `CLOUDFLARE_API_KEY` + `CF_ACCOUNT_ID` | 每天 10000 Neurons | 需代理 | 无（本地估算次数） |
| Mistral | `MISTRAL_API_KEY` | 免费层 | 需代理 | 无（本地估算次数） |

> 标注「需代理」指从中国大陆访问该境外站点通常需要代理；NVIDIA NIM 与国内平台（硅基流动、魔搭）可直连。

## 二、使用方法

技能自带脚本 `scripts/free_llm.py`（纯标准库，无第三方依赖）。所有命令从该技能目录运行。

### 1. 查看平台与所需环境变量
```bash
python3 scripts/free_llm.py list
```

### 2. 查看某平台的免费模型 ID
```bash
python3 scripts/free_llm.py models nvidia_nim    # 输出全部 61 个 NIM 免费模型
python3 scripts/free_llm.py models groq          # 输出 Groq 免费模型
```

### 3. 查看剩余免费额度（核心功能）
```bash
python3 scripts/free_llm.py quota
```
输出示例：
```
[NVIDIA NIM] 今日已用 12 次（约 40 次/分钟限流，无每日封顶）
[Groq] 今日已用 3 次 / 每日上限 1000 → 今日剩余约 997 次（估算）
[OpenRouter] 今日免费请求剩余 987（官方实时，上限 1000）
[硅基流动] 余额 ¥88.88（官方实时）
[魔搭 ModelScope] 今日已用 0 次 / 每日上限 2000 → 今日剩余约 2000 次（估算）
...
```
- **真实剩余**：OpenRouter 与硅基流动调官方 API 实时返回（需已配置对应 Key）。
- **估算剩余**：其余平台用本地计数器（usage.json，按日期累加今日调用）结合公开每日上限推算。
- 分钟级限流（如 NIM 40 RPM）无每日封顶，只显示「今日已用」与速率提示，靠指数退避规避。

### 4. 调用模型
```bash
python3 scripts/free_llm.py chat \
  --platform nvidia_nim \
  --model deepseek-ai/deepseek-v4.1-flash \
  --prompt "用 Python 写一个快速排序"
```
也可通过环境变量传 Key：`NVIDIA_API_KEY=nvapi-xxx python3 scripts/free_llm.py chat ...`

## 三、快速上手（推荐路线）
1. 优先用 **NVIDIA NIM**（免卡、直连、模型最多）：去 build.nvidia.com 注册拿 `nvapi-` Key，设 `NVIDIA_API_KEY`。
2. 国内补充 **硅基流动 / 魔搭**（直连、额度大）：注册拿 Key，设 `SILICONFLOW_API_KEY` / `MODELSCOPE_API_KEY`。
3. 国际模型用 **OpenRouter**（真实查剩余）或 **Groq**（超快）。
4. 每次调用前先 `quota` 看剩余；主路被限流时切备用平台，配合指数退避。

## 四、重要提醒
- 免费层无 SLA，高峰可能延迟/限流（429）；生产流量请主路+兜底或本地 Ollama。
- 输入输出可能被平台记录用于改进模型，敏感数据慎用。
- NVIDIA NIM 不面向俄罗斯/巴基斯坦/伊朗等约 15 国（中国大陆可直连）。
- 免费政策、限额、模型 ID 会变动，以各官网实时信息为准；遇 404 请到官网核对模型 ID。
- 本技能只做聚合与额度展示，不替你保管 Key；Key 仅存在于你的环境变量中。

## 五、时效校正（2026-11-11 联网核验，优先于上表）

| 变更 | 结论 | 依据 |
|---|---|---|
| **Hugging Face Inference** | 免费账号的月度 inference credit 于 **2026-10 取消**，API 调用需预充值或 PRO；但**下载开源权重仍免费** | freeapihub 2026-11 横评、HF Inference Providers 说明 |
| **GitHub Models** | **2026-07-30 已完全退役**：playground / model catalog / inference API / BYOK 全部停用，含存量活跃客户 | 官方 changelog `github.blog/changelog/2026-07-30-github-models-is-now-retired/` |
| **Cerebras** | **不是永久免费**：需先绑卡才发 $5 试用额度、30 天过期；官方 FAQ 明确「No. The Free Trial is time- and credit-bounded」 | cerebras.ai/pricing、inference-docs 速率页 |
| **Groq** | 旧模型 ID 已下线（Llama 3.3 70B / 3.1 8B 于 2026-08 移除），硬编码会 404 | Groq deprecations 页 |
| **OpenRouter** | 平台仍在，提供带 `:free` 后缀的免费模型与实时剩余查询；是否使用取决于所在网络与自身合规条件 | openrouter.ai 官网 |

**当前最稳的三条主路**：魔搭 ModelScope（直连、2000 次/天、需实名）、NVIDIA NIM（直连、免卡、约 40 RPM）、硅基流动（直连、注册送额度）。
境外补充：Google AI Studio / Groq / Cloudflare Workers AI / Mistral Experiment（均需代理；Gemini 与 Mistral 免费层可能用 prompt 训练，勿传敏感数据）。

> 免费额度政策变动频繁，任何「永久免费」清单（含各类 awesome-free-llm-apis 仓库）都可能滞后，落地前务必用官方 limits 页实测一次。
