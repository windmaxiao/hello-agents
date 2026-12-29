import json

from . import weather

# 所有已登记的工具函数
available_tools = {
    "get_weather": weather.get_weather,
    "get_attraction": weather.get_attraction,
}

# 工具 schema，供模型进行 function calling 使用
tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询指定城市的实时天气",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，例如：西安",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_attraction",
            "description": "根据城市和天气搜索推荐的旅游景点及理由",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，例如：西安",
                    },
                    "weather": {
                        "type": "string",
                        "description": "天气状况描述，例如：晴，气温25摄氏度",
                    },
                },
                "required": ["city", "weather"],
            },
        },
    },
]


def execute_tool(name: str, arguments: str) -> str:
    """执行模型请求的工具调用，并把结果统一转成字符串。"""
    if name not in available_tools:
        return f"错误:未定义的工具 '{name}'"
    try:
        kwargs = json.loads(arguments) if arguments else {}
    except json.JSONDecodeError as e:
        return f"错误:工具参数不是合法的 JSON - {e}"
    if not isinstance(kwargs, dict):
        return f"错误:工具参数必须是 JSON 对象，收到 {type(kwargs).__name__}"
    try:
        return str(available_tools[name](**kwargs))
    except TypeError as e:
        return f"错误:工具 '{name}' 参数不匹配 - {e}"
    except Exception as e:
        return f"错误:执行工具 '{name}' 时出错 - {e}"
