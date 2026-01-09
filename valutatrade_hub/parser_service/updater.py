import logging
from datetime import datetime

from valutatrade_hub.core.exceptions import ApiRequestError
from valutatrade_hub.parser_service.api_clients import (
    CoinGeckoClient,
    ExchangeRateApiClient,
)
from valutatrade_hub.parser_service.config import ParserConfig
from valutatrade_hub.parser_service.storage import RatesStorage

logger = logging.getLogger(__name__)


class RatesUpdater:
    def __init__(
        self,
        config: ParserConfig,
        storage: RatesStorage,
        coingecko_client: CoinGeckoClient = None,
        exchangerate_client: ExchangeRateApiClient = None,
    ):
        self.config = config
        self.storage = storage
        self.coingecko_client = coingecko_client or CoinGeckoClient(config)
        self.exchangerate_client = exchangerate_client or ExchangeRateApiClient(config)

    def run_update(self, source: str = None):
        logger.info("Starting rates update...")
        all_rates = {}
        errors = []

        sources_to_update = []
        if source is None or source.lower() == "coingecko":
            sources_to_update.append(("coingecko", self.coingecko_client))
        if source is None or source.lower() == "exchangerate":
            sources_to_update.append(("exchangerate", self.exchangerate_client))

        for source_name, client in sources_to_update:
            try:
                logger.info(f"Fetching from {source_name}...")
                rates = client.fetch_rates()

                for pair_key, rate_data in rates.items():
                    parts = pair_key.split("_")
                    if len(parts) == 2:
                        from_curr, to_curr = parts
                        rate_value = rate_data["rate"]
                        source_label = rate_data["source"]
                        meta = rate_data.get("meta", {})

                        history_entry = self.storage.create_history_entry(
                            from_curr, to_curr, rate_value, source_label, meta
                        )
                        self.storage.save_history_entry(history_entry)

                        all_rates[pair_key] = {
                            "rate": rate_value,
                            "updated_at": history_entry["timestamp"],
                            "source": source_label,
                        }

                logger.info(f"Fetching from {source_name}... OK ({len(rates)} rates)")
            except ApiRequestError as e:
                error_msg = f"Failed to fetch from {source_name}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)
            except Exception as e:
                error_msg = f"Unexpected error from {source_name}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)

        if all_rates:
            last_refresh = datetime.utcnow().isoformat() + "Z"
            self.storage.save_rates(all_rates, last_refresh)
            logger.info(f"Writing {len(all_rates)} rates to {self.storage.rates_file_path}...")

        if errors:
            logger.warning(f"Update completed with {len(errors)} error(s)")
            return {"success": True, "rates_count": len(all_rates), "errors": errors}

        logger.info("Update successful")
        return {
            "success": True,
            "rates_count": len(all_rates),
            "last_refresh": datetime.utcnow().isoformat() + "Z",
        }

