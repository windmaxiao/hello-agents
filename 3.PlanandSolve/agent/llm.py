from typing import Dict, List, Optional

from openai import OpenAI

import config


class HelloAgentsLLM:
    """为本书 "Hello Agents" 定制的LLM客户端，兼容任何 OpenAI 接口，默认使用流式响应。"""

    def __init__(self, model: str = None, apiKey: str = None, baseUrl: str = None, timeout: int = None):
        """初始化客户端。优先使用传入参数，如果未提供，则从 config 读取。"""
        self.model = model or config.MODEL_ID
        apiKey = apiKey or config.API_KEY
        baseUrl = baseUrl or config.BASE_URL
        timeout = timeout or config.TIMEOUT

        self.client = OpenAI(api_key=apiKey, base_url=baseUrl, timeout=timeout)

    def think(self, messages: List[Dict[str, str]], temperature: float = 0) -> Optional[str]:
        """调用大语言模型进行思考，并返回其完整响应文本。"""
        print(f"🧠 正在调用 {self.model} 模型...")
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                stream=True,
            )

            # 处理流式响应
            print("✅ 大语言模型响应成功:")
            collected_content = []
            for chunk in response:
                if not chunk.choices:
                    continue
                content = chunk.choices[0].delta.content or ""
                print(content, end="", flush=True)
                collected_content.append(content)
            print()  # 在流式输出结束后换行
            return "".join(collected_content)

        except Exception as e:
            print(f"❌ 调用LLM API时发生错误: {e}")
            return None
