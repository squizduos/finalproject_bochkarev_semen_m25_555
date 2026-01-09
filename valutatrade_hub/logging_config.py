import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from valutatrade_hub.infra.settings import get_settings


def setup_logging():
    settings = get_settings()
    log_dir = Path(settings.get("log_dir", "logs"))
    log_dir.mkdir(parents=True, exist_ok=True)

    log_level = settings.get("log_level", "INFO")
    log_format_type = settings.get("log_format", "text")
    rotation_size_mb = settings.get("log_rotation_size_mb", 10)
    backup_count = settings.get("log_rotation_backup_count", 5)

    level = getattr(logging, log_level.upper(), logging.INFO)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    if log_format_type == "json":
        formatter = logging.Formatter(
            '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}',
            datefmt="%Y-%m-%dT%H:%M:%S",
        )
    else:
        formatter = logging.Formatter(
            "%(levelname)s %(asctime)s %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        )

    file_handler = RotatingFileHandler(
        log_dir / "actions.log",
        maxBytes=rotation_size_mb * 1024 * 1024,
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    return root_logger

