class InsufficientFundsError(Exception):
    """Исключение при недостаточности средств на кошельке.

    Args:
        available (float): Доступный баланс.
        required (float): Требуемая сумма.
        code (str): Код валюты.
    """

    def __init__(self, available: float, required: float, code: str):
        self.available = available
        self.required = required
        self.code = code
        message = f"Недостаточно средств: доступно {available:.4f} {code}, требуется {required:.4f} {code}"
        super().__init__(message)


class CurrencyNotFoundError(Exception):
    """Исключение при отсутствии валюты в реестре.

    Args:
        code (str): Код валюты, которая не найдена.
    """

    def __init__(self, code: str):
        self.code = code
        message = f"Неизвестная валюта '{code}'"
        super().__init__(message)


class ApiRequestError(Exception):
    """Исключение при ошибке обращения к внешнему API.

    Args:
        reason (str): Причина ошибки.
    """

    def __init__(self, reason: str):
        self.reason = reason
        message = f"Ошибка при обращении к внешнему API: {reason}"
        super().__init__(message)

