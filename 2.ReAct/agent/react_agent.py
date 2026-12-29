import re
from typing import Optional, Tuple

from agent.llm import HelloAgentsLLM
from agent.prompts import REACT_PROMPT_TEMPLATE
from agent.tools import ToolExecutor
from datetime import datetime, timedelta, timezone

WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
TZ = timezone(timedelta(hours=8)) 


class ReActAgent:
    def __init__(self, llm_client: HelloAgentsLLM, tool_executor: ToolExecutor, max_steps: int = 5):
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        self.max_steps = max_steps
        self.history = []

    def run(self, question: str) -> Optional[str]:
        """运行ReAct智能体来回答一个问题。"""
        self.history = []  # 每次运行时重置历史记录
        current_step = 0

        while current_step < self.max_steps:
            current_step += 1
            print(f"--- 第 {current_step} 步 ---")

            # 1. 格式化提示词
            tools_desc = self.tool_executor.getAvailableTools()
            history_str = "\n".join(self.history)
            prompt = REACT_PROMPT_TEMPLATE.format(
                tools=tools_desc,
                question=question,
                history=history_str,
                current_time=self._current_time(),
            )

            # 2. 调用LLM进行思考
            messages = [{"role": "user", "content": prompt}]
            response_text = self.llm_client.think(messages=messages)

            if not response_text:
                print("错误:LLM未能返回有效响应。")
                return None

            # 3. 解析LLM的输出
            thought, action = self._parse_output(response_text)

            if thought:
                print(f"思考: {thought}")

            if not action:
                print("警告:未能解析出有效的Action，已把格式要求反馈给模型重试。")
                self._append_format_error("未能解析出 Action，请严格按 Thought/Action 的格式重新作答。")
                continue

            # 4. 执行Action
            if action.startswith("Finish"):
                # 如果是Finish指令，提取最终答案并结束
                final_answer = self._parse_finish(action)
                if final_answer is None:
                    print("警告:Finish 格式无效，已把格式要求反馈给模型重试。")
                    self._append_format_error("Finish 格式错误，请使用 Finish[最终答案] 的完整格式。")
                    continue
                print(f"🎉 最终答案: {final_answer}")
                return final_answer

            tool_name, tool_input = self._parse_action(action)
            if not tool_name or not tool_input:
                print("警告:Action 格式无效，已把格式要求反馈给模型重试。")
                self._append_format_error("Action 格式错误，请使用 `tool_name[tool_input]` 的格式。")
                continue

            print(f"🎬 行动: {tool_name}[{tool_input}]")

            tool_function = self.tool_executor.getTool(tool_name)
            if not tool_function:
                observation = f"错误:未找到名为 '{tool_name}' 的工具。"
            else:
                observation = tool_function(tool_input)  # 调用真实工具

            print(f"👀 观察: {observation}")

            # 将本轮的Action和Observation添加到历史记录中
            self.history.append(f"Action: {action}")
            self.history.append(f"Observation: {observation}")

        # 循环结束
        print("已达到最大步数，流程终止。")
        return None

    def _append_format_error(self, message: str) -> None:
        """把格式错误作为观察反馈给模型，避免静默空转。"""
        self.history.append(f"Observation: {message}")

    def _parse_output(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """解析LLM的输出，提取Thought和Action。"""
        # Thought: 匹配到 Action: 或文本末尾
        thought_match = re.search(r"Thought:\s*(.*?)(?=\nAction:|$)", text, re.DOTALL)
        # Action: 只取第一个 Action 块，遇到模型自行补写的 Observation/Thought 即截断
        action_match = re.search(r"Action:\s*(.*?)(?=\n(?:Observation|Thought):|$)", text, re.DOTALL)
        thought = thought_match.group(1).strip() if thought_match else None
        action = action_match.group(1).strip() if action_match else None
        return thought, action

    def _parse_finish(self, action_text: str) -> Optional[str]:
        """解析 Finish[最终答案]，支持多行答案。"""
        match = re.match(r"Finish\[(.*)\]\s*$", action_text, re.DOTALL)
        if not match:
            return None
        return match.group(1).strip()

    def _parse_action(self, action_text: str) -> Tuple[Optional[str], Optional[str]]:
        """解析Action字符串，提取工具名称和输入。"""
        match = re.match(r"(\w+)\[(.*)\]\s*$", action_text, re.DOTALL)
        if match:
            return match.group(1), match.group(2)
        return None, None 
    # 东八区，不依赖 tzdata
    def _current_time(self) -> str:
        now = datetime.now(TZ)
        return f"{now.strftime('%Y-%m-%d %H:%M:%S')} {WEEKDAYS[now.weekday()]}"