import json
import logging
import tempfile
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class RatesStorage:
    def __init__(self, rates_file_path: str, history_file_path: str):
        self.rates_file_path = Path(rates_file_path)
        self.history_file_path = Path(history_file_path)

        self.rates_file_path.parent.mkdir(parents=True, exist_ok=True)
        self.history_file_path.parent.mkdir(parents=True, exist_ok=True)

    def load_rates(self) -> dict:
        if not self.rates_file_path.exists():
            return {"pairs": {}, "last_refresh": None}

        try:
            with open(self.rates_file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "pairs" not in data:
                    data["pairs"] = {}
                return data
        except Exception as e:
            logger.error(f"Error loading rates: {e}")
            return {"pairs": {}, "last_refresh": None}

    def save_rates(self, rates: dict, last_refresh: str):
        data = {
            "pairs": rates,
            "last_refresh": last_refresh,
        }

        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", delete=False, dir=self.rates_file_path.parent
            ) as tmp_file:
                json.dump(data, tmp_file, indent=2, ensure_ascii=False)
                tmp_path = Path(tmp_file.name)

            tmp_path.replace(self.rates_file_path)
            logger.info(f"Saved {len(rates)} rates to {self.rates_file_path}")
        except Exception as e:
            logger.error(f"Error saving rates: {e}")
            raise

    def load_history(self) -> list[dict]:
        if not self.history_file_path.exists():
            return []

        try:
            with open(self.history_file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading history: {e}")
            return []

    def save_history_entry(self, entry: dict):
        history = self.load_history()

        entry_id = entry.get("id")
        if entry_id:
            existing_ids = {e.get("id") for e in history if e.get("id")}
            if entry_id not in existing_ids:
                history.append(entry)
            else:
                for i, existing_entry in enumerate(history):
                    if existing_entry.get("id") == entry_id:
                        history[i] = entry
                        break
        else:
            history.append(entry)

        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", delete=False, dir=self.history_file_path.parent
            ) as tmp_file:
                json.dump(history, tmp_file, indent=2, ensure_ascii=False)
                tmp_path = Path(tmp_file.name)

            tmp_path.replace(self.history_file_path)
        except Exception as e:
            logger.error(f"Error saving history entry: {e}")
            raise

    def create_history_entry(
        self, from_currency: str, to_currency: str, rate: float, source: str, meta: dict
    ) -> dict:
        timestamp = datetime.utcnow().isoformat() + "Z"
        entry_id = f"{from_currency}_{to_currency}_{timestamp}"

        return {
            "id": entry_id,
            "from_currency": from_currency,
            "to_currency": to_currency,
            "rate": rate,
            "timestamp": timestamp,
            "source": source,
            "meta": meta,
        }

