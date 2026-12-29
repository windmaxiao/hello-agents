from typing import Any, Optional

from openai import OpenAI


class OpenAICompatibleClient:
    """
    一个用于调用任何兼容OpenAI接口的LLM服务的客户端。
    """
    def __init__(self, model: str, api_key: str, base_url: str):
        self.model = model
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def chat(self, messages: list[dict], tools: Optional[list[dict]] = None) -> Optional[Any]:
        """调用LLM API，返回 choices[0].message；传入 tools 时启用 function calling。"""
        print("正在调用大语言模型...")
        try:
            kwargs: dict[str, Any] = {
                "model": self.model,
                "messages": messages,
            }
            if tools:
                kwargs["tools"] = tools
            response = self.client.chat.completions.create(**kwargs)
            print("大语言模型响应成功。")
            return response.choices[0].message
        except Exception as e:
            print(f"调用LLM API时发生错误: {e}")
            return None
