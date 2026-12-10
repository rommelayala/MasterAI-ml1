from dataclasses import dataclass, field
from pathlib import Path

from txcommon import env, postgres_dsn


def _setting(name, default=None, cast=str):
    return field(default_factory=lambda: env(name, default, cast))


@dataclass(frozen=True)
class Settings:
    raw_dir: Path = _setting("RAW_DIR", "data/raw/elliptic", Path)
    max_rows: int = _setting("MAX_ROWS", "0", int)
    model_api_url: str = _setting("MODEL_API_URL", "http://localhost:8000")
    model_version: str = _setting("MODEL_VERSION", "v2-random-forest")
    batch_size: int = _setting("BATCH_SIZE", "500", int)
    network_api_url: str = _setting("NETWORK_API_URL", "https://mempool.space/api")
    network_pages: int = _setting("NETWORK_PAGES", "3", int)  # 0 turns the second source off
    bronze_dir: Path = _setting("BRONZE_DIR", "data/bronze", Path)
    interval_min: int = _setting("PIPELINE_INTERVAL_MIN", "0", int)
    db_dsn: str = field(default_factory=postgres_dsn)
