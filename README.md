# free-llm-hub · 免费大模型聚合 · 免额度直连调用

聚合多家**长期免费、免信用卡**的大模型推理平台，统一用 OpenAI 兼容接口调用，并在每次使用前后显示各平台剩余免费额度（次数 / Token / 金额）。纯 Python 标准库实现，无第三方依赖。

可作为 WorkBuddy / Claude 等 Agent 的 Skill 使用，也可独立当作命令行工具调用。

## 收录平台（长期免费层，已剔除一次性试用额度平台）

| 平台 | 环境变量 | 免费力度 | 中国大陆 | 真实剩余查询 |
|---|---|---|---|---|
| NVIDIA NIM | `NVIDIA_API_KEY` (`nvapi-`) | 61 个模型，~40 次/分 | 直连 | 本地估算 |
| Groq | `GROQ_API_KEY` | 每天 1000 次 | 需代理 | 本地估算 |
| Google Gemini | `GEMINI_API_KEY` | 免费层 Flash | 需代理 | 本地估算 |
| OpenRouter | `OPENROUTER_API_KEY` | `:free` 模型 | 需代理 | 官方实时 |
| 硅基流动 SiliconFlow | `SILICONFLOW_API_KEY` | 注册送额度 | 直连 | 官方实时 |
| 魔搭 ModelScope | `MODELSCOPE_API_KEY` | 每天 2000 次 | 直连 | 本地估算 |
| Cloudflare Workers AI | `CLOUDFLARE_API_KEY` + `CF_ACCOUNT_ID` | 每天 10000 Neurons | 需代理 | 本地估算 |
| Mistral | `MISTRAL_API_KEY` | 免费层 | 需代理 | 本地估算 |

> 免费政策、限额与模型 ID 变动频繁，详见 [SKILL.md](SKILL.md) 第五节时效校正，落地前请以各官网 limits 页为准。

## 使用

```bash
# 列出平台与所需环境变量
python3 scripts/free_llm.py list

# 查看某平台免费模型 ID
python3 scripts/free_llm.py models nvidia_nim

# 查看剩余免费额度（核心功能）
python3 scripts/free_llm.py quota

# 调用模型
NVIDIA_API_KEY=nvapi-xxx python3 scripts/free_llm.py chat \
  --platform nvidia_nim \
  --model deepseek-ai/deepseek-v4.1-flash \
  --prompt "用 Python 写一个快速排序"
```

作为 Skill 安装：把本仓库目录（含 `SKILL.md` 与 `scripts/`）复制到 Agent 的 skills 目录即可，例如 `~/.workbuddy/skills/free-llm-hub/`。

## 额度数据来源（如实说明）

- **真实剩余**：OpenRouter 调 `/api/v1/key` 取今日剩余免费请求；硅基流动调 `/v1/user/info` 取余额（元）。
- **估算剩余**：其余平台无公开剩余接口，脚本用本地计数器 `usage.json`（按日期）累加今日调用次数，结合平台公开的每日上限推算；仅有速率限制的平台只显示「今日已用」与限流提示。

## 安全与合规

- 本工具**不保管任何 API Key**，密钥只从环境变量读取，不写入文件、不上传。
- `usage.json` 仅在本地记录调用次数，已加入 `.gitignore`。
- 免费层普遍无 SLA，高峰可能限流或延迟；输入输出可能被平台记录用于改进模型，敏感数据慎用。
- 仅供个人学习、原型与测试用途；生产流量请使用付费 API 或本地部署（如 Ollama）。

## 许可证

MIT License，详见 [LICENSE](LICENSE)。
