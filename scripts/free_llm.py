#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
free-llm-hub —— 免费大模型聚合调用 + 剩余额度显示工具
====================================================
纯标准库实现（无第三方依赖），统一 OpenAI 兼容接口调用多家长期免费大模型，
并展示各平台剩余免费额度（次数或 Token/金额）。

子命令:
  list                                  列出全部平台及所需环境变量
  models <平台>                         列出该平台的免费模型 ID
  quota                                 显示各平台剩余免费额度
  chat --platform <平台> --model <ID> --prompt "..."   调用模型

平台 Key 通过环境变量传入（见 list 输出）。未配置 Key 时 quota 仍显示本地估算次数。
"""

import argparse
import datetime
import json
import os
import sys
import urllib.request
import urllib.error

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USAGE_FILE = os.path.join(SKILL_DIR, "usage.json")

# ---------------------------------------------------------------------------
# NVIDIA NIM 免费模型（61 个，已与官方 /v1/models 交叉验证；id, 显示名）
# ---------------------------------------------------------------------------
NIM_MODELS = [
    ("deepseek-ai/deepseek-v4.1-flash", "DeepSeek V4.1 Flash"),
    ("z-ai/glm-5.3", "GLM 5.3"),
    ("z-ai/glm-5.3-flash", "GLM 5.3 Flash"),
    ("stepfun-ai/step-5-preview", "Step 5 Preview"),
    ("nvidia/nemotron-3-ultra-550b-a55b", "Nemotron 3 Ultra 550B"),
    ("nvidia/nemotron-3-super-120b-a12b", "Nemotron 3 Super 120B"),
    ("moonshotai/kimi-k2.6", "Kimi K2.6"),
    ("writer/palmyra-creative-122b", "Palmyra Creative 122B"),
    ("nvidia/llama-3.1-nemotron-70b-instruct", "Llama 3.1 Nemotron 70B"),
    ("nvidia/llama-3.1-nemotron-ultra-253b-v1", "Llama 3.1 Nemotron Ultra 253B"),
    ("nvidia/llama-3.1-nemotron-51b-instruct", "Llama 3.1 Nemotron 51B"),
    ("mistralai/mixtral-8x22b-v0.1", "Mixtral 8x22B"),
    ("databricks/dbrx-instruct", "DBRX Instruct"),
    ("ai21labs/jamba-1.5-large-instruct", "Jamba 1.5 Large"),
    ("meta/llama2-70b", "Llama 2 70B"),
    ("nvidia/llama3-chatqa-1.5-70b", "Llama 3 ChatQA 1.5 70B"),
    ("mistralai/mistral-large", "Mistral Large"),
    ("mistralai/mistral-large-2-instruct", "Mistral Large 2"),
    ("nvidia/nemotron-4-340b-instruct", "Nemotron 4 340B"),
    ("01-ai/yi-large", "Yi Large"),
    ("writer/palmyra-fin-70b-32k", "Palmyra Fin 70B (32K)"),
    ("writer/palmyra-med-70b", "Palmyra Med 70B"),
    ("writer/palmyra-med-70b-32k", "Palmyra Med 70B (32K)"),
    ("nvidia/nemotron-3.5-lightning-30b-a3b", "Nemotron 3.5 Lightning 30B"),
    ("nvidia/nemotron-nano-3-30b-a3b", "Nemotron 3 Nano 30B"),
    ("google/gemma-4-31b-it", "Gemma 4 31B"),
    ("google/gemma-3-12b-it", "Gemma 3 12B"),
    ("meta/muse-glimmer-30b", "Muse Glimmer 30B"),
    ("nv-mistralai/mistral-nemo-12b-instruct", "Mistral Nemo 12B"),
    ("openai/gpt-oss-20b", "GPT-OSS 20B"),
    ("nvidia/mistral-nemo-minitron-8b-8k-instruct", "Mistral Nemo Minitron 8B (8K)"),
    ("microsoft/phi-3.5-moe-instruct", "Phi 3.5 MoE"),
    ("poolside/laguna-xs-2.1", "Laguna XS 2.1"),
    ("nvidia/cosmos-reason2-8b", "Cosmos Reason2 8B"),
    ("aisingapore/sea-lion-7b-instruct", "SEA-LION 7B"),
    ("zyphra/zamba2-7b-instruct", "Zamba2 7B"),
    ("google/gemma-3-4b-it", "Gemma 3 4B"),
    ("mistralai/mistral-7b-instruct-v0.3", "Mistral 7B v0.3"),
    ("ibm/granite-3.0-3b-a800m-instruct", "Granite 3.0 3B"),
    ("ibm/granite-3.0-8b-instruct", "Granite 3.0 8B"),
    ("google/gemma-2b", "Gemma 2B"),
    ("google/recurrentgemma-2b", "RecurrentGemma 2B"),
    ("meta/codellama-70b", "CodeLlama 70B"),
    ("mistralai/codestral-22b-instruct-v0.1", "Codestral 22B"),
    ("bigcode/starcoder2-15b", "StarCoder2 15B"),
    ("ibm/granite-34b-code-instruct", "Granite 34B Code"),
    ("ibm/granite-8b-code-instruct", "Granite 8B Code"),
    ("deepseek-ai/deepseek-coder-6.7b-instruct", "DeepSeek Coder 6.7B"),
    ("google/codegemma-1.1-7b", "CodeGemma 1.1 7B"),
    ("google/codegemma-7b", "CodeGemma 7B"),
    ("meta/llama-3.2-11b-vision-instruct", "Llama 3.2 11B Vision"),
    ("meta/llama-3.2-90b-vision-instruct", "Llama 3.2 90B Vision"),
    ("nvidia/nemotron-3.5-super-vl-120b-a12b", "Nemotron 3.5 Super VL 120B"),
    ("nvidia/nemotron-3-nano-omni-30b-a3b-reasoning", "Nemotron 3 Nano Omni 30B"),
    ("nvidia/neva-22b", "Neva 22B"),
    ("nvidia/vila", "VILA"),
    ("microsoft/phi-3-vision-128k-instruct", "Phi 3 Vision (128K)"),
    ("microsoft/kosmos-2", "Kosmos 2"),
    ("adept/fuyu-8b", "Fuyu 8B"),
    ("nvidia/riva-translate-4b-instruct-v2", "Riva Translate 4B v2"),
    ("nvidia/riva-translate-4b-instruct", "Riva Translate 4B"),
]

# ---------------------------------------------------------------------------
# 平台配置：base_url、所需环境变量、每日上限(无则 None)、每分钟限制、真实额度API、代表模型
# ---------------------------------------------------------------------------
PLATFORMS = {
    "nvidia_nim": {
        "name": "NVIDIA NIM",
        "base_url": "https://integrate.api.nvidia.com/v1",
        "env": "NVIDIA_API_KEY",
        "daily_limit": None,   # 只有约40次/分钟限流，无每日封顶
        "rpm": 40,
        "quota_api": None,
        "real_quota": False,
        "note": "61模型；中国大陆可直连；免卡",
        "models": NIM_MODELS,
    },
    "groq": {
        "name": "Groq",
        "base_url": "https://api.groq.com/openai/v1",
        "env": "GROQ_API_KEY",
        "daily_limit": 1000,
        "rpm": None,
        "quota_api": None,
        "real_quota": False,
        "note": "每天1000次；LPU超快；需代理",
        "models": [
            ("llama-3.3-70b-versatile", "Llama 3.3 70B"),
            ("qwen/qwen3.8-27b", "Qwen 3.8 27B"),
            ("gemma2-9b-it", "Gemma 2 9B"),
            ("mixtral-8x7b-32768", "Mixtral 8x7B"),
            ("llama-3.1-8b-instant", "Llama 3.1 8B Instant"),
        ],
    },
    "gemini": {
        "name": "Google Gemini (AI Studio)",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "env": "GEMINI_API_KEY",
        "daily_limit": None,
        "rpm": None,
        "quota_api": None,
        "real_quota": False,
        "note": "免费层 Flash 模型；需代理",
        "models": [
            ("gemini-3.8-flash", "Gemini 3.8 Flash"),
            ("gemini-3.8-flash-lite", "Gemini 3.8 Flash-Lite"),
            ("gemini-2.5-flash", "Gemini 2.5 Flash"),
        ],
    },
    "openrouter": {
        "name": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1",
        "env": "OPENROUTER_API_KEY",
        "daily_limit": 1000,   # 充值$10后为1000；新账户50。取上限展示
        "rpm": 20,
        "quota_api": "openrouter",   # 真实查询今日剩余免费请求
        "real_quota": True,
        "note": ":free 后缀模型；可实时查今日剩余；需代理",
        "models": [
            ("nvidia/nemotron-3-ultra-550b-a55b:free", "Nemotron 3 Ultra (free)"),
            ("nvidia/nemotron-3.5-lightning:free", "Nemotron 3.5 Lightning (free)"),
            ("google/gemma-4-31b-it:free", "Gemma 4 31B (free)"),
            ("qwen/qwen3.8-27b:free", "Qwen 3.8 27B (free)"),
            ("meta/llama-3.3-70b-instruct:free", "Llama 3.3 70B (free)"),
            ("openrouter/auto", "Auto 路由(自动选可用免费模型)"),
        ],
    },
    "siliconflow": {
        "name": "硅基流动 SiliconFlow",
        "base_url": "https://api.siliconflow.cn/v1",
        "env": "SILICONFLOW_API_KEY",
        "daily_limit": None,   # 按余额(Token)计费，非按次
        "rpm": None,
        "quota_api": "siliconflow",  # 真实查询余额(元)
        "real_quota": True,
        "note": "注册送2000万Token；余额制；中国大陆直连",
        "models": [
            ("deepseek-ai/DeepSeek-V3", "DeepSeek V3"),
            ("Qwen/Qwen3-235B-A22B", "Qwen3 235B"),
            ("Qwen/Qwen2.5-72B-Instruct", "Qwen2.5 72B"),
            ("THUDM/glm-4-9b-chat", "GLM-4 9B"),
            ("meta-llama/Llama-3.3-70B-Instruct", "Llama 3.3 70B"),
        ],
    },
    "modelscope": {
        "name": "魔搭 ModelScope",
        "base_url": "https://api.modelscope.cn/v1",
        "env": "MODELSCOPE_API_KEY",
        "daily_limit": 2000,
        "rpm": None,
        "quota_api": None,
        "real_quota": False,
        "note": "每天2000次；2万+模型；中国大陆直连",
        "models": [
            ("Qwen/Qwen2.5-72B-Instruct", "Qwen2.5 72B"),
            ("deepseek-ai/DeepSeek-V3", "DeepSeek V3"),
            ("ZhipuAI/glm-4-9b-chat", "GLM-4 9B"),
            ("Qwen/Qwen2.5-7B-Instruct", "Qwen2.5 7B"),
        ],
    },
    "huggingface": {
        "name": "Hugging Face Inference",
        "base_url": "https://router.huggingface.co/v1",
        "env": "HF_API_KEY",
        "daily_limit": None,
        "rpm": None,
        "quota_api": None,
        "real_quota": False,
        "note": "月度免费额度；需代理",
        "models": [
            ("mistralai/Mistral-7B-Instruct-v0.3", "Mistral 7B"),
            ("meta-llama/Llama-3.1-8B-Instruct", "Llama 3.1 8B"),
            ("google/gemma-2-9b-it", "Gemma 2 9B"),
            ("Qwen/Qwen2.5-7B-Instruct", "Qwen2.5 7B"),
        ],
    },
    "cloudflare": {
        "name": "Cloudflare Workers AI",
        "base_url": None,   # 运行时用 CF_ACCOUNT_ID 拼接
        "base_tmpl": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1",
        "env": "CLOUDFLARE_API_KEY",
        "env2": "CF_ACCOUNT_ID",
        "daily_limit": 10000,   # Neurons/天
        "rpm": None,
        "quota_api": None,
        "real_quota": False,
        "note": "每天10000 Neurons；需代理",
        "models": [
            ("@cf/qwen/qwen3.8-27b", "Qwen 3.8 27B"),
            ("@cf/meta/llama-3.3-70b-instruct", "Llama 3.3 70B"),
            ("@cf/mistral/mistral-7b-instruct-v0.1", "Mistral 7B"),
        ],
    },
    "mistral": {
        "name": "Mistral La Plateforme",
        "base_url": "https://api.mistral.ai/v1",
        "env": "MISTRAL_API_KEY",
        "daily_limit": None,
        "rpm": None,
        "quota_api": None,
        "real_quota": False,
        "note": "免费层；需代理",
        "models": [
            ("mistral-large-latest", "Mistral Large"),
            ("open-mistral-7b", "Open Mistral 7B"),
            ("codestral-latest", "Codestral"),
            ("ministral-8b-latest", "Ministral 8B"),
        ],
    },
}


# ---------------------------------------------------------------------------
# 本地用量计数（按日期 + 平台）
# ---------------------------------------------------------------------------
def _today():
    return datetime.date.today().isoformat()


def get_daily_count(platform):
    if not os.path.exists(USAGE_FILE):
        return 0
    try:
        with open(USAGE_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data.get(_today(), {}).get(platform, 0)
    except Exception:
        return 0


def inc_daily_count(platform):
    data = {}
    if os.path.exists(USAGE_FILE):
        try:
            with open(USAGE_FILE, encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
    day = _today()
    data.setdefault(day, {})
    data[day][platform] = data[day].get(platform, 0) + 1
    # 清理 7 天前的记录，避免无限增长
    cutoff = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    data = {d: v for d, v in data.items() if d >= cutoff}
    with open(USAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------------------
# 网络请求封装
# ---------------------------------------------------------------------------
def http_get_json(url, api_key=None, timeout=20):
    req = urllib.request.Request(url, headers={})
    if api_key:
        req.add_header("Authorization", f"Bearer {api_key}")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def chat_completion(base_url, api_key, model, prompt, temperature=0.7, max_tokens=1024):
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            resp = json.loads(r.read().decode())
        return resp["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        return f"[HTTP 错误 {e.code}] {e.read().decode()[:400]}"
    except Exception as e:
        return f"[调用失败] {e}"


# ---------------------------------------------------------------------------
# 子命令实现
# ---------------------------------------------------------------------------
def cmd_list():
    print("免费大模型聚合平台（均免信用卡、OpenAI 兼容）：\n")
    for key, cfg in PLATFORMS.items():
        print(f"● {cfg['name']}  [{key}]")
        print(f"    所需环境变量: {cfg['env']}" + (f" + {cfg['env2']}" if cfg.get('env2') else ""))
        print(f"    免费力度: {cfg['note']}")
        print(f"    真实剩余查询: {'有（官方实时）' if cfg['real_quota'] else '无（本地估算次数）'}")
        print()


def cmd_models(platform):
    if platform not in PLATFORMS:
        print(f"[错误] 未知平台: {platform}（可用 list 查看）")
        sys.exit(1)
    models = PLATFORMS[platform]["models"]
    print(f"{PLATFORMS[platform]['name']} 免费模型（{len(models)} 个，以官网实时为准）：\n")
    for mid, mname in models:
        print(f"  - {mid:<48} {mname}")


def cmd_quota():
    print("各平台剩余免费额度：\n")
    for key, cfg in PLATFORMS.items():
        used = get_daily_count(key)
        api_key = os.environ.get(cfg["env"])
        if cfg["quota_api"] == "openrouter" and api_key:
            try:
                d = http_get_json(f"{cfg['base_url']}/key", api_key)
                fmd = d.get("data", {}).get("free_model_daily_requests", {})
                rem = fmd.get("remaining")
                lim = fmd.get("limit")
                print(f"[{cfg['name']}] 今日免费请求剩余 {rem}（官方实时，上限 {lim}）")
                continue
            except Exception as e:
                print(f"[{cfg['name']}] 官方实时查询失败（{e}），改用估算")
        if cfg["quota_api"] == "siliconflow" and api_key:
            try:
                d = http_get_json("https://api.siliconflow.cn/v1/user/info", api_key)
                bal = d.get("data", {}).get("balance")
                print(f"[{cfg['name']}] 余额 ¥{bal}（官方实时）")
                continue
            except Exception as e:
                print(f"[{cfg['name']}] 官方实时查询失败（{e}），改用估算")
        # 估算
        if cfg["daily_limit"]:
            rem = max(0, cfg["daily_limit"] - used)
            print(f"[{cfg['name']}] 今日已用 {used} / 上限 {cfg['daily_limit']} → 今日剩余约 {rem} 次（估算）")
        else:
            rpm = cfg.get("rpm")
            rpm_tip = f"（约 {rpm} 次/分钟限流）" if rpm else ""
            print(f"[{cfg['name']}] 今日已用 {used} 次{rpm_tip}，无每日封顶（估算）")


def cmd_chat(platform, model, prompt, temperature, max_tokens):
    if platform not in PLATFORMS:
        print(f"[错误] 未知平台: {platform}（可用 list 查看）")
        sys.exit(1)
    cfg = PLATFORMS[platform]
    api_key = os.environ.get(cfg["env"])
    if not api_key:
        print(f"[错误] 未设置环境变量 {cfg['env']}，无法调用。请先配置该平台的免费 API Key。")
        sys.exit(1)
    # 解析 base_url（Cloudflare 需 account id）
    base_url = cfg["base_url"]
    if base_url is None and cfg.get("base_tmpl"):
        account = os.environ.get(cfg.get("env2", ""), "")
        if not account:
            print(f"[错误] Cloudflare 需设置环境变量 {cfg['env2']}（账户 ID）")
            sys.exit(1)
        base_url = cfg["base_tmpl"].format(account_id=account)

    print(f"[调用] {cfg['name']} / {model}")
    out = chat_completion(base_url, api_key, model, prompt, temperature, max_tokens)
    print("-" * 60)
    print(out)
    print("-" * 60)
    # 调用后计数（成功视为一次）
    inc_daily_count(platform)
    print(f"[额度] {cfg['name']} 今日已用 {get_daily_count(platform)} 次（估算）")


def main():
    ap = argparse.ArgumentParser(description="免费大模型聚合调用 + 剩余额度显示")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="列出全部平台及所需环境变量")
    pm = sub.add_parser("models", help="列出某平台的免费模型 ID")
    pm.add_argument("platform")
    sub.add_parser("quota", help="显示各平台剩余免费额度")
    pc = sub.add_parser("chat", help="调用模型")
    pc.add_argument("--platform", required=True)
    pc.add_argument("--model", required=True)
    pc.add_argument("--prompt", required=True)
    pc.add_argument("--temperature", type=float, default=0.7)
    pc.add_argument("--max-tokens", type=int, default=1024)

    args = ap.parse_args()
    if args.cmd == "list":
        cmd_list()
    elif args.cmd == "models":
        cmd_models(args.platform)
    elif args.cmd == "quota":
        cmd_quota()
    elif args.cmd == "chat":
        cmd_chat(args.platform, args.model, args.prompt, args.temperature, args.max_tokens)


if __name__ == "__main__":
    main()
