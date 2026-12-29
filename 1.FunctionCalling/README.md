# FunctionCalling

基于 OpenAI 兼容接口原生 **Function Calling** 实现的工具调用智能体：模型返回结构化的 `tool_calls`，代码执行工具并把结果以 `role=tool` 写回上下文，驱动“思考 → 调工具 → 再思考”的循环。

## 目录结构

```text
1.FunctionCalling/
├── .env.example
├── .gitignore
├── config.py                  # 读取并校验 .env 配置
├── main.py                    # 入口：消息组装与主循环
└── agent/
    ├── __init__.py
    ├── llm.py                 # OpenAICompatibleClient，支持传入 tools
    ├── prompts.py             # AGENT_SYSTEM_PROMPT
    └── tools/
        ├── __init__.py
        ├── registry.py        # tools_schema、available_tools、execute_tool
        └── weather.py         # get_weather（wttr.in）、get_attraction（Tavily）
```

## 环境准备

- Python 3.11（3.10+ 一般也可）
- 安装依赖：

```bash
pip install openai requests tavily-python
```

- 复制 `.env.example` 为 `.env` 并填入真实密钥：

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | 是 | LLM API Key |
| `DEEPSEEK_BASE_URL` | 否 | 默认 `https://api.deepseek.com` |
| `DEEPSEEK_MODEL` | 否 | 默认 `deepseek-flash` |
| `TAVILY_API_KEY` | 是 | Tavily 搜索 Key，供 `get_attraction` 使用 |

## 运行

```bash
cd 1.FunctionCalling
python main.py
```

默认问题：“你好，请帮我查询一下今天西安的天气，然后根据天气推荐一个合适的旅游景点。”，最多循环 5 次；可在 `main.py` 中修改 `user_prompt` 或循环次数。

## 运行流程

1. `main.py` 将 `system`（`AGENT_SYSTEM_PROMPT`）和 `user` 消息连同 `tools_schema` 一起传给模型
2. 模型返回 `message`：
   - 没有 `tool_calls`：视为已给出最终答案，结束；
   - 有 `tool_calls`：把助手的工具调用请求追加进 `messages`
3. 遍历每个 `tool_call`，调用 `execute_tool(name, arguments)`：
   - 校验工具名、`json.loads` 解析参数、检查异常并统一返回字符串
   - 以 `role=tool` + `tool_call_id` 回填结果
4. 进入下一轮循环，直到模型不再调用工具或达到最大循环次数

## 工具

| 工具 | 参数 | 说明 |
| --- | --- | --- |
| `get_weather(city)` | `city` | 调用 `wttr.in` 查询指定城市实时天气 |
| `get_attraction(city, weather)` | `city`、`weather` | 调用 Tavily 搜索适合当前天气的旅游景点及理由 |

## 新增工具

1. 在 `agent/tools/weather.py`（或新文件）中实现工具函数，返回字符串
2. 在 `agent/tools/registry.py` 的 `available_tools` 中登记函数映射
3. 在 `tools_schema` 中补充对应的 function schema
4. 在 `agent/prompts.py` 的系统提示词中说明工具用途

## 注意

- `.env` 不要提交版本库，只保留 `.env.example`
- 运行时会访问 LLM、Tavily 和 `wttr.in`，需要网络可用
- `config.py` 在导入时校验必填环境变量，缺失会直接抛出 `RuntimeError`
