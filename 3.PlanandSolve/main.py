import config  # 加载并校验 .env 配置
from agent.llm import HelloAgentsLLM
from agent.plan_and_solve_agent import PlanAndSolveAgent

USER_QUESTION = "一个水果店周一卖出了15个苹果。周二卖出的苹果数量是周一的两倍。周三卖出的数量比周二少了5个。请问这三天总共卖出了多少个苹果？"


def build_agent() -> PlanAndSolveAgent:
    """创建 LLM 客户端并返回 PlanAndSolveAgent。"""
    llm_client = HelloAgentsLLM()
    return PlanAndSolveAgent(llm_client)


if __name__ == '__main__':
    agent = build_agent()
    agent.run(USER_QUESTION)
