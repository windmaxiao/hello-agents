# Hello-Agents 学习实践

本项目用于学习 **Agent（智能体）** 的开发，内容参考开源教程 [datawhalechina/Hello-Agents](https://github.com/datawhalechina/Hello-Agents)，按教程章节逐步手写并实践不同的 Agent 实现范式。

## 目录结构

```text
hello-agents/
├── 1.FunctionCalling/     # 范式一：原生 Function Calling（结构化 tool_calls）
├── 2.ReAct/               # 范式二：ReAct 文本协议（Thought / Action / Observation）
└── 3.PlanandSolve/        # 范式三：Plan-and-Solve（先规划，后执行）
```

每个子目录都是可独立运行的示例，包含自己的 `README.md`、`config.py`、`main.py` 和 `agent/` 包。

## 已实现模块

| 模块 | 说明 | 核心思路 |
| --- | --- | --- |
| [1.FunctionCalling](./1.FunctionCalling/README.md) | 基于 OpenAI 兼容接口原生 Function Calling 的智能体 | 模型返回结构化 `tool_calls`，代码执行工具并以 `role=tool` + `tool_call_id` 回填上下文，驱动“思考 → 调工具 → 再思考”循环 |
| [2.ReAct](./2.ReAct/README.md) | 基于 ReAct 文本协议的工具调用智能体 | 模型以文本输出 `Thought` / `Action`，代码用正则解析 `Action`、执行工具并把结果作为 `Observation` 追加到历史，循环直到 `Finish` 或达到 `max_steps` |
| [3.PlanandSolve](./3.PlanandSolve/README.md) | 基于 Plan-and-Solve 范式的问答智能体 | `Planner` 将问题拆解为有序步骤列表，`Executor` 按步骤逐步调用 LLM 求解并累积历史，最后一步结果作为最终答案 |

各模块的工具清单、提示词约定与实现细节见对应目录下的 `README.md`。

## 环境准备

- Python 3.11（3.10+ 一般也可）
- 在对应模块目录下安装依赖：

```bash
# FunctionCalling
cd 1.FunctionCalling
pip install openai requests tavily-python

# ReAct
cd 2.ReAct
pip install openai google-search-results

# PlanandSolve
cd 3.PlanandSolve
pip install openai
```

- 复制各模块的 `.env.example` 为 `.env` 并填入真实密钥，然后运行：

```bash
cd 1.FunctionCalling
python main.py

# 或
cd 2.ReAct
python main.py

# 或
cd 3.PlanandSolve
python main.py
```

> `.env` 已被 `.gitignore` 忽略，请勿提交到版本库。

## 学习记录

- 通过对比 `FunctionCalling` 与 `ReAct` 两种实现，理解“结构化工具调用”与“文本协议解析”在可靠性、提示词约束和代码复杂度上的差异。
- 通过 `PlanandSolve` 理解“先规划、后执行”的分阶段范式，以及模型输出列表/步骤解析时的容错处理。
- 新增工具、调整模型或更换问题入口时，参考各模块 `README.md` 中的“新增工具”“运行”“注意”等章节。
