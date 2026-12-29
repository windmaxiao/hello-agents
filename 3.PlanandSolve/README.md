# PlanandSolve

用 **Plan-and-Solve** 范式（先规划、后执行）实现的问答智能体：`Planner` 将问题拆解成有序的步骤列表，`Executor` 按步骤逐步调用 LLM 求解并累积历史，最后一步的结果作为最终答案。

## 目录结构

```text
3.PlanandSolve/
├── .env.example
├── .gitignore
├── config.py                        # 读取并校验 .env 配置
├── main.py                          # 入口：创建 LLM 客户端并运行 PlanAndSolveAgent
└── agent/
    ├── __init__.py
    ├── llm.py                       # HelloAgentsLLM：流式调用并拼接完整文本
    ├── prompts.py                   # PLANNER_PROMPT_TEMPLATE / EXECUTOR_PROMPT_TEMPLATE
    ├── planner.py                   # Planner：生成计划并用 ast.literal_eval 解析
    ├── executor.py                  # Executor：按计划逐步执行
    └── plan_and_solve_agent.py      # PlanAndSolveAgent：先规划后执行的编排
```

## 环境准备

- Python 3.11（3.10+ 一般也可）
- 安装依赖：

```bash
pip install openai
```

- 复制 `.env.example` 为 `.env` 并填入真实密钥：

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `LLM_API_KEY` | 是 | LLM API Key |
| `LLM_MODEL_ID` | 是 | 模型名，例如 `deepseek-flash` |
| `LLM_BASE_URL` | 是 | 接口地址，例如 `https://api.deepseek.com` |
| `LLM_TIMEOUT` | 否 | 超时秒数，默认 `60` |

## 运行

```bash
cd 3.PlanandSolve
python main.py
```

默认问题：“一个水果店周一卖出了15个苹果。周二卖出的苹果数量是周一的两倍。周三卖出的数量比周二少了5个。请问这三天总共卖出了多少个苹果？”，可在 `main.py` 中修改 `USER_QUESTION`。

## 运行流程

`PlanAndSolveAgent.run(question)` 分为两个阶段：

1. **规划（`Planner.plan`）**
   - 将问题格式化进 `PLANNER_PROMPT_TEMPLATE`，要求模型在 ```` ```python ```` 代码块中输出 Python 列表
   - 截取代码块内容并用 `ast.literal_eval` 安全解析为列表，解析失败时打印错误并返回 `[]`
2. **执行（`Executor.execute`）**
   - 按顺序遍历计划中的每个步骤，将原始问题、完整计划、已完成步骤与结果、当前步骤格式化进 `EXECUTOR_PROMPT_TEMPLATE`
   - 每步结果追加到 `history`，最后一步的输出作为最终答案返回
3. 若计划为空，`PlanAndSolveAgent.run()` 打印“无法生成有效的行动计划。”并终止

## 提示词约定

`agent/prompts.py` 中的模板：

- `PLANNER_PROMPT_TEMPLATE` 要求模型只输出 ```` ```python ```` 包裹的 Python 字符串列表，占位符 `{question}`
- `EXECUTOR_PROMPT_TEMPLATE` 要求模型只回答“当前步骤”，占位符 `{question}`、`{plan}`、`{history}`、`{current_step}`

修改模板时须保留上述占位符，并与 `Planner.plan()` / `Executor.execute()` 的 `format(...)` 参数一致；模板里的字面花括号需要写成 `{{ }}`。

## 注意

- `.env` 不要提交版本库，只保留 `.env.example`
- 运行时会访问 LLM 接口，需要网络可用
- 计划解析依赖模型按约定输出 ```` ```python ```` 代码块，模板或模型变化时需同步检查解析逻辑
- `config.py` 在导入时校验必填环境变量，缺失会直接抛出 `RuntimeError`
