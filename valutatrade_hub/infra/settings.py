import json
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).parent.parent.parent


class SettingsLoader:
    """Загрузчик настроек с паттерном Singleton.

    Загружает настройки из config.json и pyproject.toml,
    предоставляя единую точку доступа к конфигурации.
    """
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if SettingsLoader._initialized:
            return
        SettingsLoader._initialized = True

        self._config = {}
        self._load_config()

    def _load_config(self):
        config_file = BASE_DIR / "config.json"
        if config_file.exists():
            with open(config_file, "r", encoding="utf-8") as f:
                self._config = json.load(f)
        else:
            self._config = self._get_default_config()

        pyproject_file = BASE_DIR / "pyproject.toml"
        if pyproject_file.exists():
            try:
                try:
                    import tomllib
                except ImportError:
                    import tomli as tomllib
                with open(pyproject_file, "rb") as f:
                    pyproject_data = tomllib.load(f)
                    tool_config = pyproject_data.get("tool", {}).get("valutatrade", {})
                    self._config.update(tool_config)
            except Exception:
                pass

    def _get_default_config(self) -> dict:
        return {
            "data_dir": str(BASE_DIR / "data"),
            "rates_ttl_seconds": 300,
            "default_base_currency": "USD",
            "log_dir": str(BASE_DIR / "logs"),
            "log_level": "INFO",
            "log_format": "text",
            "log_rotation_size_mb": 10,
            "log_rotation_backup_count": 5,
        }

    def get(self, key: str, default: Any = None) -> Any:
        """Получает значение настройки по ключу.

        Args:
            key (str): Ключ настройки.
            default (Any, optional): Значение по умолчанию, если ключ не найден.

        Returns:
            Any: Значение настройки или default.
        """
        return self._config.get(key, default)

    def reload(self):
        """Перезагружает настройки из файлов конфигурации."""
        self._config = {}
        self._load_config()


_settings = SettingsLoader()


def get_settings() -> SettingsLoader:
    """Возвращает экземпляр SettingsLoader (Singleton).

    Returns:
        SettingsLoader: Единственный экземпляр загрузчика настроек.
    """
    return _settings

