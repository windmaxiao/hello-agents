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


MODEL_ID = _require_env("LLM_MODEL_ID")
API_KEY = _require_env("LLM_API_KEY")
BASE_URL = _require_env("LLM_BASE_URL")
TIMEOUT = int(os.environ.get("LLM_TIMEOUT", "60"))
SERPAPI_API_KEY = _require_env("SERPAPI_API_KEY")
