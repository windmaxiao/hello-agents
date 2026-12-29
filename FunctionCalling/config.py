import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent / ".env"


def _load_env(path: Path) -> None:
    """加载 .env 文件到环境变量，已存在的环境变量优先。"""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env(ENV_FILE)


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"缺少环境变量 {name}，请在 .env 中配置（可参考 .env.example）")
    return value


API_KEY = _require_env("DEEPSEEK_API_KEY")
BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
MODEL_ID = os.environ.get("DEEPSEEK_MODEL", "deepseek-flash")
TAVILY_API_KEY = _require_env("TAVILY_API_KEY")
