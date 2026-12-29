from datetime import datetime, timedelta, timezone

WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

def get_current_time(timezone_name: str = "Asia/Shanghai") -> str:
    """返回当前时间。ReAct 只能传一个字符串参数，这里约定传时区名或留空。"""
    # 目前只实现东八区，其他时区可自行扩展
    now = datetime.now(timezone(timedelta(hours=8)))
    return (
        f"{now.strftime('%Y-%m-%d %H:%M:%S')} {WEEKDAYS[now.weekday()]}，"
        f"时区 Asia/Shanghai (UTC+8)"
    )