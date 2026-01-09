from abc import ABC, abstractmethod

from valutatrade_hub.core.exceptions import CurrencyNotFoundError


class Currency(ABC):
    """Абстрактный базовый класс для валют.

    Базовый класс для представления валют с общими атрибутами
    и абстрактным методом получения информации для отображения.
    """

    def __init__(self, name: str, code: str):
        if not name or not name.strip():
            raise ValueError("Имя валюты не может быть пустым")
        if not code or not code.strip():
            raise ValueError("Код валюты не может быть пустым")
        if not code.isupper():
            raise ValueError("Код валюты должен быть в верхнем регистре")
        if len(code) < 2 or len(code) > 5:
            raise ValueError("Код валюты должен быть от 2 до 5 символов")
        if " " in code:
            raise ValueError("Код валюты не может содержать пробелы")

        self.name = name
        self.code = code

    @abstractmethod
    def get_display_info(self) -> str:
        pass


class FiatCurrency(Currency):
    """Фиатная валюта с информацией о стране эмиссии.

    Представляет фиатную валюту, выпускаемую государством или центральным банком.
    """

    def __init__(self, name: str, code: str, issuing_country: str):
        super().__init__(name, code)
        if not issuing_country or not issuing_country.strip():
            raise ValueError("Страна эмиссии не может быть пустой")
        self.issuing_country = issuing_country

    def get_display_info(self) -> str:
        return f"[FIAT] {self.code} — {self.name} (Issuing: {self.issuing_country})"


class CryptoCurrency(Currency):
    """Криптовалюта с информацией об алгоритме и капитализации.

    Представляет криптовалюту с информацией о консенсусном алгоритме
    и рыночной капитализации.
    """

    def __init__(self, name: str, code: str, algorithm: str, market_cap: float = 0.0):
        super().__init__(name, code)
        if not algorithm or not algorithm.strip():
            raise ValueError("Алгоритм не может быть пустым")
        self.algorithm = algorithm
        self.market_cap = float(market_cap)

    def get_display_info(self) -> str:
        mcap_str = f"{self.market_cap:.2e}" if self.market_cap > 0 else "N/A"
        return f"[CRYPTO] {self.code} — {self.name} (Algo: {self.algorithm}, MCAP: {mcap_str})"


_CURRENCY_REGISTRY: dict[str, Currency] = {}


def _init_registry():
    global _CURRENCY_REGISTRY
    if _CURRENCY_REGISTRY:
        return

    _CURRENCY_REGISTRY["USD"] = FiatCurrency("US Dollar", "USD", "United States")
    _CURRENCY_REGISTRY["EUR"] = FiatCurrency("Euro", "EUR", "Eurozone")
    _CURRENCY_REGISTRY["RUB"] = FiatCurrency("Russian Ruble", "RUB", "Russia")
    _CURRENCY_REGISTRY["BTC"] = CryptoCurrency("Bitcoin", "BTC", "SHA-256", 1.12e12)
    _CURRENCY_REGISTRY["ETH"] = CryptoCurrency("Ethereum", "ETH", "Ethash", 4.5e11)


def get_currency(code: str) -> Currency:
    """Возвращает объект валюты по коду.

    Args:
        code (str): Код валюты (например, "USD", "BTC").

    Returns:
        Currency: Объект валюты (FiatCurrency или CryptoCurrency).

    Raises:
        CurrencyNotFoundError: Если валюта с указанным кодом не найдена.
    """
    if not code or not code.strip():
        raise CurrencyNotFoundError(code)
    code_upper = code.upper()
    _init_registry()
    if code_upper not in _CURRENCY_REGISTRY:
        raise CurrencyNotFoundError(code)
    return _CURRENCY_REGISTRY[code_upper]

