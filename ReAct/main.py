import config  # 加载并校验 .env 配置
from agent.llm import HelloAgentsLLM
from agent.react_agent import ReActAgent
from agent.tools import ToolExecutor, search, get_current_time

SEARCH_DESCRIPTION = "一个网页搜索引擎。当你需要回答关于时事、事实以及在你的知识库中找不到的信息时，应使用此工具。"
CURRENT_TIME_DESCRIPTION = "一个返回当前时间的工具。当你需要回答关于时间的问题时，应使用此工具。"
USER_QUESTION = "BYD 系列最畅销的车是哪个系列？"


def build_agent(max_steps: int = 5) -> ReActAgent:
    """创建工具执行器并注册工具，返回配置好的 ReActAgent。"""
    tool_executor = ToolExecutor()
    tool_executor.registerTool("Search", SEARCH_DESCRIPTION, search)
    tool_executor.registerTool("CurrentTime", CURRENT_TIME_DESCRIPTION, get_current_time)

    print("\n--- 可用的工具 ---")
    print(tool_executor.getAvailableTools())

    llm_client = HelloAgentsLLM()
    return ReActAgent(llm_client=llm_client, tool_executor=tool_executor, max_steps=max_steps)


if __name__ == '__main__':
    agent = build_agent()
    agent.run(USER_QUESTION)
