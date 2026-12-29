# ReAct

用 **ReAct 文本协议**（`Thought` / `Action` / `Observation`）实现的工具调用智能体：模型以文本形式输出思考与行动，代码用正则解析 `Action`、调用工具、把结果作为 `Observation` 追加到历史，再进入下一轮，最多 `max_steps` 步。

## 目录结构

```text
2.ReAct/
├── .env.example
├── config.py                  # 读取并校验 .env 配置
├── main.py                    # 入口：注册工具并运行 ReActAgent
└── agent/
    ├── __init__.py
    ├── llm.py                 # HelloAgentsLLM：流式调用并拼接完整文本
    ├── prompts.py             # REACT_PROMPT_TEMPLATE
    ├── react_agent.py         # ReActAgent：思考、解析、执行、回填循环
    └── tools/
        ├── __init__.py        # 导出 ToolExecutor、search、get_current_time
        ├── executor.py        # ToolExecutor：工具注册表 + 按名获取
        ├── search.py          # Search：SerpApi 网页搜索
        └── clock.py           # CurrentTime：返回东八区当前时间
```

## 环境准备

- Python 3.11（3.10+ 一般也可）
- 安装依赖：

```bash
pip install openai google-search-results
```

- 复制 `.env.example` 为 `.env` 并填入真实密钥：

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `LLM_API_KEY` | 是 | LLM API Key |
| `LLM_MODEL_ID` | 是 | 模型名，例如 `deepseek-flash` |
| `LLM_BASE_URL` | 是 | 接口地址，例如 `https://api.deepseek.com` |
| `LLM_TIMEOUT` | 否 | 超时秒数，默认 `60` |
| `SERPAPI_API_KEY` | 是 | SerpApi Key，供 `Search` 使用 |

## 运行

```bash
cd 2.ReAct
python main.py
```

默认问题：“BYD 系列最畅销的车是哪个系列？”，`max_steps` 默认 5；可在 `main.py` 中修改 `USER_QUESTION` 或调用 `build_agent(max_steps=...)`。

## 运行流程

`ReActAgent.run(question)` 在 `max_steps` 内循环：

1. 取 `ToolExecutor.getAvailableTools()` 生成的工具描述，结合 `history` 与当前东八区时间，格式化进 `REACT_PROMPT_TEMPLATE`
2. 调用 `HelloAgentsLLM.think()` 以流式方式获取模型完整输出
3. `_parse_output()` 用正则提取 `Thought` 与第一个 `Action`（遇到模型自行补写的 `Observation:` / `Thought:` 会截断）
4. 分支处理：
   - `Action: Finish[最终答案]`：用 `_parse_finish()` 解析（支持多行答案）并返回
   - `Action: tool_name[tool_input]`：`_parse_action()` 拆分后用 `ToolExecutor.getTool()` 取函数并执行，把 `Action` 与 `Observation` 追加进 `history`
5. 解析失败或格式不对时，把格式要求作为 `Observation` 反馈给模型重试，而不是直接终止
6. 超过 `max_steps` 仍未 `Finish` 则打印“已达到最大步数，流程终止。”并返回 `None`

## 工具

| 工具 | 输入 | 说明 |
| --- | --- | --- |
| `Search[query]` | 搜索关键词字符串 | SerpApi 的 Google 搜索，优先返回 `answer_box` / 知识图谱，其次返回前三条 `organic_results` 摘要 |
| `CurrentTime[timezone]` | 时区名，可留空 | 返回东八区当前时间；目前仅实现 `Asia/Shanghai` |

## 提示词约定

`agent/prompts.py` 的 `REACT_PROMPT_TEMPLATE` 中要求模型：

- 每次回复只输出一组 `Thought:` 和 `Action:`，输出完 `Action:` 立即结束
- 禁止自行编写 `Observation:`
- 信息足够时直接 `Finish[最终答案]`
- 以每轮注入的 `当前时间` 为准，不依赖训练数据中的时间

修改模板时须保留 `{tools}`、`{question}`、`{history}`、`{current_time}` 占位符，并与 `ReActAgent.run()` 的 `format(...)` 参数一致；模板里的字面花括号需要写成 `{{ }}`。

## 新增工具

1. 在 `agent/tools/` 下新建模块实现函数（ReAct 只支持单字符串参数，可参考 `clock.py` 接收时区名或留空）
2. 在 `agent/tools/__init__.py` 中导入并加入 `__all__`
3. 在 `main.py` 的 `build_agent()` 中调用 `tool_executor.registerTool(名称, 描述, 函数)` 注册，描述会展示给模型

## 注意

- `.env` 不要提交版本库，只保留 `.env.example`
- 运行时会访问 LLM 和 SerpApi，需要网络可用
- 模型输出协议是文本约定，依赖提示词约束与正则解析；如需更强约束，可在 `agent/llm.py` 的请求中加 `stop=["\nObservation:", "Observation:", "\nThought:"]` 强制截断
- `config.py` 在导入时校验必填环境变量，缺失会直接抛出 `RuntimeError`
