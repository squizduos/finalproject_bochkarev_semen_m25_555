import functools
import logging
from datetime import datetime
from typing import Any, Callable

logger = logging.getLogger(__name__)


def log_action(action: str, verbose: bool = False):
    """Декоратор для логирования действий пользователя.

    Args:
        action (str): Тип действия для логирования (например, "BUY", "SELL").
        verbose (bool, optional): Включить подробное логирование. По умолчанию False.

    Returns:
        Callable: Декоратор функции.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            timestamp = datetime.now().isoformat()
            username = "unknown"
            user_id = None
            currency_code = None
            amount = None
            rate = None
            base = None

            if args:
                if hasattr(args[0], "user_id"):
                    user_id = args[0].user_id
                    if hasattr(args[0], "username"):
                        username = args[0].username
                elif isinstance(args[0], int):
                    user_id = args[0]

            if "currency_code" in kwargs:
                currency_code = kwargs["currency_code"]
            elif len(args) > 1:
                currency_code = args[1] if isinstance(args[1], str) else None

            if "amount" in kwargs:
                amount = kwargs["amount"]
            elif len(args) > 2:
                amount = args[2] if isinstance(args[2], (int, float)) else None

            if "rate" in kwargs:
                rate = kwargs["rate"]
            if "base" in kwargs:
                base = kwargs["base"]

            try:
                result = func(*args, **kwargs)
                result_status = "OK"
                error_type = None
                error_message = None

                log_data = {
                    "timestamp": timestamp,
                    "action": action,
                    "username": username,
                    "user_id": user_id,
                    "currency_code": currency_code,
                    "amount": amount,
                    "rate": rate,
                    "base": base,
                    "result": result_status,
                }

                if verbose:
                    log_data["verbose"] = True

                log_msg = (
                    f"{action} user='{username}'"
                    + (f" user_id={user_id}" if user_id else "")
                    + (f" currency='{currency_code}'" if currency_code else "")
                    + (f" amount={amount:.4f}" if amount is not None else "")
                    + (f" rate={rate:.2f}" if rate is not None else "")
                    + (f" base='{base}'" if base else "")
                    + f" result={result_status}"
                )

                logger.info(log_msg)

                return result

            except Exception as e:
                result_status = "ERROR"
                error_type = type(e).__name__
                error_message = str(e)

                log_msg = (
                    f"{action} user='{username}'"
                    + (f" user_id={user_id}" if user_id else "")
                    + (f" currency='{currency_code}'" if currency_code else "")
                    + (f" amount={amount:.4f}" if amount is not None else "")
                    + (f" rate={rate:.2f}" if rate is not None else "")
                    + (f" base='{base}'" if base else "")
                    + f" result={result_status} error_type={error_type} error_message='{error_message}'"
                )

                logger.error(log_msg)
                raise

        return wrapper

    return decorator

