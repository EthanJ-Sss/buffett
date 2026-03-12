# Shopee Compass API 调用指南

## 概述

Shopee Compass API 是一个兼容 OpenAI SDK 的 LLM 服务接口，支持多种模型包括 GPT 和 Gemini 系列。

## 基本配置

### 认证信息

| 配置项 | 值 |
|--------|-----|
| Base URL | `https://compass.llm.shopee.io/compass-api/v1` |
| API Key | `33444f10b849fcfc5bbf2f0c40e29e087b7c889435383471d24164e4d10d0a1b` |
| 协议 | 兼容 OpenAI API 格式 |

### 安装依赖

```bash
pip install openai
```

## 快速开始

### 基础调用示例

```python
from openai import OpenAI

# 初始化客户端
client = OpenAI(
    api_key='33444f10b849fcfc5bbf2f0c40e29e087b7c889435383471d24164e4d10d0a1b',
    base_url='https://compass.llm.shopee.io/compass-api/v1',
)

# 发起对话请求
response = client.chat.completions.create(
    model="gpt-5.2",  # 或其他支持的模型
    messages=[
        {"role": "user", "content": "你好，请介绍一下你自己"}
    ],
    max_completion_tokens=1000  # 注意：使用 max_completion_tokens 而非 max_tokens
)

# 获取响应
print(response.choices[0].message.content)
```

## 支持的模型

### GPT 系列

| 模型名称 | 说明 |
|----------|------|
| `gpt-5.2` | GPT-5.2 模型 (实际版本: gpt-5.2-2025-12-11) |
| `compass-v2` | Compass 自有模型 |

### Gemini 系列

| 模型名称 | 说明 |
|----------|------|
| `gemini-2.5-pro` | Google Gemini 2.5 Pro (实际版本: google/gemini-2.5-pro) |

> **注意**: 具体支持的模型列表可能会更新，如遇到 `model not supported` 错误，请确认模型名称是否正确。

## 重要参数说明

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 模型名称 |
| `messages` | array | 是 | 对话消息列表 |
| `max_completion_tokens` | integer | 否 | 最大生成 token 数 |
| `temperature` | float | 否 | 温度参数 (0-2) |
| `top_p` | float | 否 | Top-p 采样参数 |
| `stream` | boolean | 否 | 是否启用流式输出 |

### 注意事项

1. **使用 `max_completion_tokens` 而非 `max_tokens`**
   - Compass API 不支持 `max_tokens` 参数
   - 必须使用 `max_completion_tokens` 来限制输出长度

2. **消息格式**
   ```python
   messages = [
       {"role": "system", "content": "你是一个有帮助的助手"},
       {"role": "user", "content": "用户问题"},
       {"role": "assistant", "content": "助手回复"},
       {"role": "user", "content": "后续问题"}
   ]
   ```

## 流式输出

```python
from openai import OpenAI

client = OpenAI(
    api_key='33444f10b849fcfc5bbf2f0c40e29e087b7c889435383471d24164e4d10d0a1b',
    base_url='https://compass.llm.shopee.io/compass-api/v1',
)

# 流式调用
stream = client.chat.completions.create(
    model="gpt-5.2",
    messages=[{"role": "user", "content": "写一首诗"}],
    max_completion_tokens=500,
    stream=True
)

for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

## 响应格式

```python
# 响应对象结构
response.model           # 实际使用的模型名称
response.choices[0].message.content  # 生成的文本内容
response.usage.prompt_tokens         # 输入 token 数
response.usage.completion_tokens     # 输出 token 数
response.usage.total_tokens          # 总 token 数
```

## 错误处理

```python
from openai import OpenAI, APIError, AuthenticationError

client = OpenAI(
    api_key='33444f10b849fcfc5bbf2f0c40e29e087b7c889435383471d24164e4d10d0a1b',
    base_url='https://compass.llm.shopee.io/compass-api/v1',
)

try:
    response = client.chat.completions.create(
        model="gpt-5.2",
        messages=[{"role": "user", "content": "Hello"}],
        max_completion_tokens=100
    )
    print(response.choices[0].message.content)
    
except AuthenticationError:
    print("API Key 无效，请检查认证信息")
    
except APIError as e:
    if e.status_code == 404:
        print(f"模型不支持: {e.message}")
    elif e.status_code == 400:
        print(f"请求参数错误: {e.message}")
    else:
        print(f"API 错误: {e}")
        
except Exception as e:
    print(f"未知错误: {e}")
```

## 常见错误

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| 400 | `Unsupported parameter: 'max_tokens'` | 使用 `max_completion_tokens` 替代 |
| 404 | `model not supported` | 检查模型名称是否正确 |
| 401 | 认证失败 | 检查 API Key 是否正确 |

## 完整示例

```python
# -*- coding: utf-8 -*-
from openai import OpenAI

# 配置
API_KEY = "33444f10b849fcfc5bbf2f0c40e29e087b7c889435383471d24164e4d10d0a1b"
BASE_URL = "https://compass.llm.shopee.io/compass-api/v1"

def chat_with_compass(
    prompt: str,
    model: str = "gpt-5.2",
    system_prompt: str = None,
    max_tokens: int = 1000
) -> str:
    """
    调用 Compass API 进行对话
    
    Args:
        prompt: 用户输入
        model: 模型名称 (gpt-5.2, gemini-2.5-pro, etc.)
        system_prompt: 系统提示词
        max_tokens: 最大生成 token 数
        
    Returns:
        模型生成的回复文本
    """
    client = OpenAI(
        api_key=API_KEY,
        base_url=BASE_URL
    )
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_completion_tokens=max_tokens
    )
    
    return response.choices[0].message.content

# 使用示例
if __name__ == "__main__":
    # 调用 GPT-5.2
    result = chat_with_compass(
        prompt="解释什么是机器学习",
        model="gpt-5.2"
    )
    print("GPT-5.2:", result)
    
    # 调用 Gemini
    result = chat_with_compass(
        prompt="解释什么是深度学习",
        model="gemini-2.5-pro"
    )
    print("Gemini:", result)
```

## 环境变量配置（推荐）

建议将 API Key 存储在环境变量中：

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get("COMPASS_API_KEY"),
    base_url="https://compass.llm.shopee.io/compass-api/v1"
)
```

设置环境变量：

```bash
# Windows PowerShell
$env:COMPASS_API_KEY = "your-api-key"

# Linux/Mac
export COMPASS_API_KEY="your-api-key"
```

---

## 快速参考

```python
# 最简调用模板
from openai import OpenAI

client = OpenAI(
    api_key="33444f10b849fcfc5bbf2f0c40e29e087b7c889435383471d24164e4d10d0a1b",
    base_url="https://compass.llm.shopee.io/compass-api/v1"
)

response = client.chat.completions.create(
    model="gpt-5.2",  # 可选: gemini-2.5-pro, compass-v2
    messages=[{"role": "user", "content": "你的问题"}],
    max_completion_tokens=1000  # 重要：不要用 max_tokens
)

print(response.choices[0].message.content)
```
