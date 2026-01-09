import logging
import time
from abc import ABC, abstractmethod

import requests

from valutatrade_hub.core.exceptions import ApiRequestError
from valutatrade_hub.parser_service.config import ParserConfig

logger = logging.getLogger(__name__)


class BaseApiClient(ABC):
    def __init__(self, config: ParserConfig):
        self.config = config

    @abstractmethod
    def fetch_rates(self) -> dict:
        pass


class CoinGeckoClient(BaseApiClient):
    def fetch_rates(self) -> dict:
        crypto_ids = []
        crypto_map = {}

        for code in self.config.CRYPTO_CURRENCIES:
            if code in self.config.CRYPTO_ID_MAP:
                crypto_id = self.config.CRYPTO_ID_MAP[code]
                crypto_ids.append(crypto_id)
                crypto_map[crypto_id] = code

        if not crypto_ids:
            return {}

        ids_param = ",".join(crypto_ids)
        url = f"{self.config.COINGECKO_URL}?ids={ids_param}&vs_currencies=usd"

        start_time = time.time()
        try:
            response = requests.get(url, timeout=self.config.REQUEST_TIMEOUT)
            request_ms = int((time.time() - start_time) * 1000)

            if response.status_code != 200:
                raise ApiRequestError(
                    f"CoinGecko API returned status {response.status_code}: {response.text}"
                )

            data = response.json()
            result = {}

            for crypto_id, rates in data.items():
                if crypto_id in crypto_map:
                    code = crypto_map[crypto_id]
                    if "usd" in rates:
                        pair_key = f"{code}_{self.config.BASE_CURRENCY}"
                        result[pair_key] = {
                            "rate": float(rates["usd"]),
                            "source": "CoinGecko",
                            "meta": {
                                "raw_id": crypto_id,
                                "request_ms": request_ms,
                                "status_code": response.status_code,
                            },
                        }

            return result

        except requests.exceptions.RequestException as e:
            raise ApiRequestError(f"Network error while fetching from CoinGecko: {str(e)}")
        except Exception as e:
            raise ApiRequestError(f"Error parsing CoinGecko response: {str(e)}")


class ExchangeRateApiClient(BaseApiClient):
    def fetch_rates(self) -> dict:
        url = f"{self.config.EXCHANGERATE_API_URL}/{self.config.EXCHANGERATE_API_KEY}/latest/{self.config.BASE_CURRENCY}"

        start_time = time.time()
        try:
            response = requests.get(url, timeout=self.config.REQUEST_TIMEOUT)
            request_ms = int((time.time() - start_time) * 1000)

            if response.status_code == 429:
                raise ApiRequestError("ExchangeRate-API: Too many requests. Please wait and try again later.")

            if response.status_code != 200:
                raise ApiRequestError(
                    f"ExchangeRate-API returned status {response.status_code}: {response.text}"
                )

            data = response.json()

            if data.get("result") != "success":
                raise ApiRequestError(f"ExchangeRate-API error: {data.get('error-type', 'Unknown error')}")

            rates = data.get("rates", {})
            result = {}

            for code in self.config.FIAT_CURRENCIES:
                if code in rates:
                    pair_key = f"{code}_{self.config.BASE_CURRENCY}"
                    result[pair_key] = {
                        "rate": float(rates[code]),
                        "source": "ExchangeRate-API",
                        "meta": {
                            "request_ms": request_ms,
                            "status_code": response.status_code,
                            "base_code": data.get("base_code"),
                        },
                    }

            return result

        except requests.exceptions.RequestException as e:
            raise ApiRequestError(f"Network error while fetching from ExchangeRate-API: {str(e)}")
        except Exception as e:
            if isinstance(e, ApiRequestError):
                raise
            raise ApiRequestError(f"Error parsing ExchangeRate-API response: {str(e)}")

