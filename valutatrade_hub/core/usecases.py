import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional

from valutatrade_hub.core.currencies import get_currency
from valutatrade_hub.core.exceptions import (
    ApiRequestError,
    CurrencyNotFoundError,
    InsufficientFundsError,
)
from valutatrade_hub.core.models import User, Portfolio
from valutatrade_hub.decorators import log_action
from valutatrade_hub.infra.database import get_database
from valutatrade_hub.infra.settings import get_settings
from valutatrade_hub.core.utils import (
    dict_to_portfolio,
    dict_to_user,
    portfolio_to_dict,
    user_to_dict,
    get_exchange_rate,
    update_rate_cache,
)


def _get_db():
    return get_database()


def _get_settings():
    return get_settings()


@log_action("REGISTER")
def create_user(username: str, password: str) -> User:
    """Создаёт нового пользователя и пустой портфель.

    Args:
        username (str): Имя пользователя.
        password (str): Пароль пользователя.

    Returns:
        User: Созданный объект пользователя.

    Raises:
        ValueError: Если пользователь с таким именем уже существует.
    """
    db = _get_db()
    users = db.load_users()
    if any(u["username"] == username for u in users):
        raise ValueError("Пользователь с таким именем уже существует")

    user_id = max([u["user_id"] for u in users], default=0) + 1
    salt = secrets.token_hex(8)
    hashed_password = hashlib.sha256((password + salt).encode()).hexdigest()
    registration_date = datetime.now()

    user = User(
        user_id=user_id,
        username=username,
        hashed_password=hashed_password,
        salt=salt,
        registration_date=registration_date,
    )

    users.append(user_to_dict(user))
    db.save_users(users)

    portfolio = Portfolio(user_id=user_id)
    save_portfolio(portfolio)

    return user


def get_user_by_id(user_id: int) -> Optional[User]:
    db = _get_db()
    users = db.load_users()
    user_data = next((u for u in users if u["user_id"] == user_id), None)
    if user_data:
        return dict_to_user(user_data)
    return None


def get_user_by_username(username: str) -> Optional[User]:
    db = _get_db()
    users = db.load_users()
    user_data = next((u for u in users if u["username"] == username), None)
    if user_data:
        return dict_to_user(user_data)
    return None


@log_action("LOGIN")
def authenticate_user(username: str, password: str) -> Optional[User]:
    user = get_user_by_username(username)
    if user and user.verify_password(password):
        return user
    return None


def update_user(user: User):
    db = _get_db()
    users = db.load_users()
    for i, u in enumerate(users):
        if u["user_id"] == user.user_id:
            users[i] = user_to_dict(user)
            db.save_users(users)
            return
    raise ValueError("Пользователь не найден")


def get_portfolio_by_user_id(user_id: int) -> Optional[Portfolio]:
    db = _get_db()
    portfolios = db.load_portfolios()
    users = db.load_users()
    user_objects = [dict_to_user(u) for u in users]

    portfolio_data = next(
        (p for p in portfolios if p["user_id"] == user_id), None
    )
    if portfolio_data:
        return dict_to_portfolio(portfolio_data, user_objects)

    portfolio = Portfolio(user_id=user_id)
    user = next((u for u in user_objects if u.user_id == user_id), None)
    if user:
        portfolio.user = user
    return portfolio


def save_portfolio(portfolio: Portfolio):
    db = _get_db()
    portfolios = db.load_portfolios()
    portfolio_dict = portfolio_to_dict(portfolio)

    for i, p in enumerate(portfolios):
        if p["user_id"] == portfolio.user_id:
            portfolios[i] = portfolio_dict
            db.save_portfolios(portfolios)
            return

    portfolios.append(portfolio_dict)
    db.save_portfolios(portfolios)


@log_action("BUY")
def buy_currency(user_id: int, currency_code: str, amount: float):
    """Покупает валюту, списывая средства с USD кошелька.

    Args:
        user_id (int): ID пользователя.
        currency_code (str): Код покупаемой валюты.
        amount (float): Количество покупаемой валюты.

    Returns:
        dict: Словарь с информацией о покупке (currency, amount, rate, cost_usd, old_balance, old_usd_balance, new_usd_balance).

    Raises:
        ValueError: Если amount не является положительным числом.
        CurrencyNotFoundError: Если валюта не найдена.
        InsufficientFundsError: Если недостаточно средств в USD кошельке.
        ApiRequestError: Если не удалось получить курс валюты.
    """
    if amount <= 0:
        raise ValueError("amount должен быть положительным числом")

    try:
        get_currency(currency_code)
    except CurrencyNotFoundError:
        raise

    portfolio = get_portfolio_by_user_id(user_id)
    if not portfolio:
        portfolio = Portfolio(user_id=user_id)
        save_portfolio(portfolio)

    usd_wallet = portfolio.get_wallet("USD")
    if not usd_wallet:
        portfolio.add_currency("USD")
        usd_wallet = portfolio.get_wallet("USD")

    if currency_code not in portfolio.wallets:
        portfolio.add_currency(currency_code)

    if currency_code == "USD":
        if usd_wallet.balance < amount:
            raise InsufficientFundsError(usd_wallet.balance, amount, "USD")
        target_wallet = portfolio.get_wallet(currency_code)
        old_balance = target_wallet.balance
        usd_wallet.withdraw(amount)
        target_wallet.deposit(amount)
        save_portfolio(portfolio)
        return {
            "currency": currency_code,
            "amount": amount,
            "rate": 1.0,
            "cost_usd": amount,
            "old_balance": old_balance,
        }

    price_per_unit = get_exchange_rate(currency_code, "USD")
    if price_per_unit <= 0:
        raise ApiRequestError(f"Не удалось получить курс для {currency_code}→USD")

    total_cost = amount * price_per_unit
    if usd_wallet.balance < total_cost:
        raise InsufficientFundsError(usd_wallet.balance, total_cost, "USD")

    target_wallet = portfolio.get_wallet(currency_code)
    old_balance = target_wallet.balance
    old_usd_balance = usd_wallet.balance
    usd_wallet.withdraw(total_cost)
    target_wallet.deposit(amount)
    save_portfolio(portfolio)

    return {
        "currency": currency_code,
        "amount": amount,
        "rate": price_per_unit,
        "cost_usd": total_cost,
        "old_balance": old_balance,
        "old_usd_balance": old_usd_balance,
        "new_usd_balance": usd_wallet.balance,
    }


@log_action("SELL")
def sell_currency(user_id: int, currency_code: str, amount: float):
    """Продаёт валюту, начисляя средства на USD кошелёк.

    Args:
        user_id (int): ID пользователя.
        currency_code (str): Код продаваемой валюты.
        amount (float): Количество продаваемой валюты.

    Returns:
        dict: Словарь с информацией о продаже (currency, amount, rate, revenue_usd, old_balance, old_usd_balance, new_usd_balance).

    Raises:
        ValueError: Если amount не является положительным числом или портфель не найден.
        CurrencyNotFoundError: Если валюта не найдена или кошелёк отсутствует.
        InsufficientFundsError: Если недостаточно средств в кошельке продаваемой валюты.
        ApiRequestError: Если не удалось получить курс валюты.
    """
    if amount <= 0:
        raise ValueError("amount должен быть положительным числом")

    try:
        get_currency(currency_code)
    except CurrencyNotFoundError:
        raise

    portfolio = get_portfolio_by_user_id(user_id)
    if not portfolio:
        raise ValueError("Портфель не найден")

    wallet = portfolio.get_wallet(currency_code)
    if not wallet:
        raise CurrencyNotFoundError(f"У вас нет кошелька '{currency_code}'")

    if wallet.balance < amount:
        raise InsufficientFundsError(wallet.balance, amount, currency_code)

    usd_wallet = portfolio.get_wallet("USD")
    if not usd_wallet:
        portfolio.add_currency("USD")
        usd_wallet = portfolio.get_wallet("USD")

    price_per_unit = get_exchange_rate(currency_code, "USD")
    if price_per_unit <= 0:
        raise ApiRequestError(f"Не удалось получить курс для {currency_code}→USD")

    total_revenue = amount * price_per_unit
    old_balance = wallet.balance
    old_usd_balance = usd_wallet.balance
    wallet.withdraw(amount)
    usd_wallet.deposit(total_revenue)
    save_portfolio(portfolio)

    return {
        "currency": currency_code,
        "amount": amount,
        "rate": price_per_unit,
        "revenue_usd": total_revenue,
        "old_balance": old_balance,
        "old_usd_balance": old_usd_balance,
        "new_usd_balance": usd_wallet.balance,
    }


@log_action("WITHDRAWAL")
def withdrawal(user_id: int, amount: float):
    """Пополняет USD кошелёк на указанную сумму.

    Args:
        user_id (int): ID пользователя.
        amount (float): Сумма для пополнения.

    Returns:
        dict: Словарь с информацией о пополнении (amount, old_balance, new_balance).

    Raises:
        ValueError: Если amount не является положительным числом.
    """
    if amount <= 0:
        raise ValueError("amount должен быть положительным числом")

    portfolio = get_portfolio_by_user_id(user_id)
    if not portfolio:
        portfolio = Portfolio(user_id=user_id)
        save_portfolio(portfolio)

    usd_wallet = portfolio.get_wallet("USD")
    if not usd_wallet:
        portfolio.add_currency("USD")
        usd_wallet = portfolio.get_wallet("USD")

    old_balance = usd_wallet.balance
    usd_wallet.deposit(amount)
    save_portfolio(portfolio)

    return {
        "amount": amount,
        "old_balance": old_balance,
        "new_balance": usd_wallet.balance,
    }


def get_rate(from_code: str, to_code: str):
    """Получает курс валюты с учётом TTL кеша.

    Args:
        from_code (str): Код исходной валюты.
        to_code (str): Код целевой валюты.

    Returns:
        dict: Словарь с информацией о курсе (from, to, rate, updated_at).

    Raises:
        CurrencyNotFoundError: Если одна из валют не найдена.
        ApiRequestError: Если не удалось получить курс.
    """
    try:
        get_currency(from_code)
        get_currency(to_code)
    except CurrencyNotFoundError:
        raise

    settings = _get_settings()
    ttl_seconds = settings.get("rates_ttl_seconds", 300)

    db = _get_db()
    rates_data = db.load_rates()

    pair_key = f"{from_code}_{to_code}"
    needs_refresh = True

    if pair_key in rates_data:
        rate_info = rates_data[pair_key]
        if isinstance(rate_info, dict) and "updated_at" in rate_info:
            try:
                updated_at = datetime.fromisoformat(rate_info["updated_at"])
                if datetime.now() - updated_at < timedelta(seconds=ttl_seconds):
                    needs_refresh = False
            except Exception:
                pass

    if needs_refresh:
        try:
            rate = get_exchange_rate(from_code, to_code)
            if rate <= 0:
                raise ApiRequestError(f"Не удалось получить курс {from_code}→{to_code}")
            update_rate_cache(from_code, to_code, rate)
        except Exception as e:
            if isinstance(e, ApiRequestError):
                raise
            raise ApiRequestError(str(e))

    rate = get_exchange_rate(from_code, to_code)
    updated_at = datetime.now().isoformat()

    if pair_key in rates_data and isinstance(rates_data[pair_key], dict):
        updated_at = rates_data[pair_key].get("updated_at", updated_at)

    return {
        "from": from_code,
        "to": to_code,
        "rate": rate,
        "updated_at": updated_at,
    }
