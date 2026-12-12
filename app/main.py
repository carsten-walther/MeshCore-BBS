"""MeshCore BBS — entry point."""

import asyncio
import logging
import logging.handlers
import os

from webadmin import run_web_admin

from bbs.bbs import MeshCoreBBS
from bbs.config import DEFAULT_CONFIG_PATH, load_config

_LOG_FORMAT = "%(asctime)s %(levelname)-8s %(name)s: %(message)s"


def _setup_logging(log_file: str, backup_count: int, level: str = "INFO") -> None:
    root = logging.getLogger()
    root.setLevel(getattr(logging, level, logging.INFO))

    if not root.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(_LOG_FORMAT))
        root.addHandler(handler)

    if log_file:
        file_handler = logging.handlers.TimedRotatingFileHandler(
            log_file,
            when="midnight",
            backupCount=backup_count,
            encoding="utf-8",
        )
        file_handler.setFormatter(logging.Formatter(_LOG_FORMAT))
        root.addHandler(file_handler)


async def main() -> None:
    # Config path is taken from BBS_CONFIG if set (used by the container to
    # point at /data/config.yaml), otherwise defaults to ./config.yaml.
    config_path = os.environ.get("BBS_CONFIG", str(DEFAULT_CONFIG_PATH))
    cfg = load_config(config_path)
    _setup_logging(cfg.bbs.logging.file, cfg.bbs.logging.backup_count, cfg.bbs.logging.level)

    bbs = MeshCoreBBS(cfg)
    await asyncio.gather(bbs.start(), run_web_admin())


if __name__ == "__main__":
    asyncio.run(main())
