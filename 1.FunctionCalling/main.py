import config  # 加载 .env 配置
from agent.llm import OpenAICompatibleClient
from agent.prompts import AGENT_SYSTEM_PROMPT
from agent.tools import execute_tool, tools_schema

llm = OpenAICompatibleClient(
    model=config.MODEL_ID,
    api_key=config.API_KEY,
    base_url=config.BASE_URL,
)

# --- 1. 初始化 ---
user_prompt = "你好，请帮我查询一下今天西安的天气，然后根据天气推荐一个合适的旅游景点。"
messages = [
    {"role": "system", "content": AGENT_SYSTEM_PROMPT},
    {"role": "user", "content": user_prompt},
]

print(f"用户输入: {user_prompt}\n" + "="*40)

# --- 2. 运行主循环 ---
for i in range(5): # 设置最大循环次数
    print(f"--- 循环 {i+1} ---\n")

    # 2.1. 调用LLM进行思考（传入 tools 启用 function calling）
    message = llm.chat(messages, tools=tools_schema)
    if message is None:
        print("模型调用失败，任务终止。")
        break

    if message.content:
        print(f"模型输出:\n{message.content}\n")

    # 2.2. 没有工具调用，说明模型已给出最终答案
    if not message.tool_calls:
        print(f"任务完成，最终答案: {message.content}")
        break

    # 2.3. 将助手的工具调用请求写回上下文
    messages.append({
        "role": "assistant",
        "content": message.content or "",
        "tool_calls": [
            {
                "id": tool_call.id,
                "type": "function",
                "function": {
                    "name": tool_call.function.name,
                    "arguments": tool_call.function.arguments,
                },
            }
            for tool_call in message.tool_calls
        ],
    })

    # 2.4. 执行所有工具调用，并以 role=tool 回填结果
    for tool_call in message.tool_calls:
        name = tool_call.function.name
        arguments = tool_call.function.arguments
        print(f"调用工具: {name}({arguments})")
        observation = execute_tool(name, arguments)
        print(f"Observation: {observation}\n" + "="*40)
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": observation,
        })
else:
    print("已达到最大循环次数，任务未完成。")
