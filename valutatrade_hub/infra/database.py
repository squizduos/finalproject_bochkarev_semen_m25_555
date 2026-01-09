import json
import threading
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.parent


class DatabaseManager:
    _instance = None
    _initialized = False
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if DatabaseManager._initialized:
            return
        DatabaseManager._initialized = True

        try:
            from valutatrade_hub.infra.settings import get_settings
            settings = get_settings()
            self.data_dir = Path(settings.get("data_dir", BASE_DIR / "data"))
        except Exception:
            self.data_dir = BASE_DIR / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.users_file = self.data_dir / "users.json"
        self.portfolios_file = self.data_dir / "portfolios.json"
        self.rates_file = self.data_dir / "rates.json"

    def load_users(self) -> list[dict]:
        with self._lock:
            if not self.users_file.exists():
                return []
            try:
                with open(self.users_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []

    def save_users(self, users: list[dict]):
        with self._lock:
            with open(self.users_file, "w", encoding="utf-8") as f:
                json.dump(users, f, indent=2, ensure_ascii=False)

    def load_portfolios(self) -> list[dict]:
        with self._lock:
            if not self.portfolios_file.exists():
                return []
            try:
                with open(self.portfolios_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []

    def save_portfolios(self, portfolios: list[dict]):
        with self._lock:
            with open(self.portfolios_file, "w", encoding="utf-8") as f:
                json.dump(portfolios, f, indent=2, ensure_ascii=False)

    def load_rates(self) -> dict:
        with self._lock:
            if not self.rates_file.exists():
                return {}
            try:
                with open(self.rates_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}

    def save_rates(self, rates: dict):
        with self._lock:
            with open(self.rates_file, "w", encoding="utf-8") as f:
                json.dump(rates, f, indent=2, ensure_ascii=False)


_database = DatabaseManager()


def get_database() -> DatabaseManager:
    return _database

