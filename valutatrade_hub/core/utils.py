from datetime import datetime

from valutatrade_hub.core.currencies import get_currency
from valutatrade_hub.core.exceptions import CurrencyNotFoundError
from valutatrade_hub.core.models import User, Wallet, Portfolio
from valutatrade_hub.infra.database import get_database


def load_users() -> list[dict]:
    db = get_database()
    return db.load_users()


def save_users(users: list[dict]):
    db = get_database()
    db.save_users(users)


def load_portfolios() -> list[dict]:
    db = get_database()
    return db.load_portfolios()


def save_portfolios(portfolios: list[dict]):
    db = get_database()
    db.save_portfolios(portfolios)


def load_rates() -> dict:
    db = get_database()
    return db.load_rates()


def save_rates(rates: dict):
    db = get_database()
    db.save_rates(rates)


def validate_currency_code(code: str) -> str:
    if not code or not code.strip():
        raise CurrencyNotFoundError(code)
    code_upper = code.upper()
    try:
        get_currency(code_upper)
        return code_upper
    except CurrencyNotFoundError:
        raise


def get_exchange_rate(from_currency: str, to_currency: str) -> float:
    if from_currency == to_currency:
        return 1.0

    from_upper = validate_currency_code(from_currency)
    to_upper = validate_currency_code(to_currency)

    rates_data = load_rates()
    pair_key = f"{from_upper}_{to_upper}"

    if pair_key in rates_data:
        rate_info = rates_data[pair_key]
        if isinstance(rate_info, dict) and "rate" in rate_info:
            return float(rate_info["rate"])

    reverse_pair = f"{to_upper}_{from_upper}"
    if reverse_pair in rates_data:
        rate_info = rates_data[reverse_pair]
        if isinstance(rate_info, dict) and "rate" in rate_info:
            return 1.0 / float(rate_info["rate"])

    default_rates = {
        ("EUR", "USD"): 1.0786,
        ("BTC", "USD"): 59337.21,
        ("RUB", "USD"): 0.01016,
        ("ETH", "USD"): 3720.00,
        ("USD", "EUR"): 0.927,
        ("USD", "BTC"): 0.00001685,
        ("USD", "RUB"): 98.42,
        ("USD", "ETH"): 0.0002688,
    }

    pair = (from_currency, to_currency)
    if pair in default_rates:
        return default_rates[pair]

    if from_currency == "USD":
        if to_currency == "EUR":
            return 0.927
        elif to_currency == "BTC":
            return 0.00001685
        elif to_currency == "RUB":
            return 98.42
        elif to_currency == "ETH":
            return 0.0002688

    if to_currency == "USD":
        if from_currency == "EUR":
            return 1.0786
        elif from_currency == "BTC":
            return 59337.21
        elif from_currency == "RUB":
            return 0.01016
        elif from_currency == "ETH":
            return 3720.00

    return 1.0


def get_exchange_rates() -> dict:
    rates_data = load_rates()
    result = {"USD": 1.0}

    for key, value in rates_data.items():
        if key in ["source", "last_refresh"]:
            continue
        if isinstance(value, dict) and "rate" in value:
            parts = key.split("_")
            if len(parts) == 2:
                from_curr, to_curr = parts
                if to_curr == "USD":
                    result[from_curr] = float(value["rate"])

    if not result or len(result) == 1:
        result = {
            "USD": 1.0,
            "EUR": 1.0786,
            "BTC": 59337.21,
            "RUB": 0.01016,
            "ETH": 3720.00,
        }

    return result


def update_rate_cache(from_currency: str, to_currency: str, rate: float):
    from_upper = validate_currency_code(from_currency)
    to_upper = validate_currency_code(to_currency)

    rates_data = load_rates()
    pair_key = f"{from_upper}_{to_upper}"
    rates_data[pair_key] = {
        "rate": rate,
        "updated_at": datetime.now().isoformat(),
    }
    rates_data["last_refresh"] = datetime.now().isoformat()
    rates_data["source"] = "ParserService"
    save_rates(rates_data)


def user_to_dict(user: User) -> dict:
    return {
        "user_id": user.user_id,
        "username": user.username,
        "hashed_password": user.hashed_password,
        "salt": user.salt,
        "registration_date": user.registration_date.isoformat(),
    }


def dict_to_user(data: dict) -> User:
    return User(
        user_id=data["user_id"],
        username=data["username"],
        hashed_password=data["hashed_password"],
        salt=data["salt"],
        registration_date=datetime.fromisoformat(data["registration_date"]),
    )


def portfolio_to_dict(portfolio: Portfolio) -> dict:
    wallets_dict = {}
    for currency_code, wallet in portfolio.wallets.items():
        wallets_dict[currency_code] = {
            "currency_code": wallet.currency_code,
            "balance": wallet.balance,
        }
    return {
        "user_id": portfolio.user_id,
        "wallets": wallets_dict,
    }


def dict_to_portfolio(data: dict, users: list[User]) -> Portfolio:
    user_id = data["user_id"]
    user = next((u for u in users if u.user_id == user_id), None)

    wallets = {}
    for currency_code, wallet_data in data.get("wallets", {}).items():
        wallets[currency_code] = Wallet(
            currency_code=wallet_data["currency_code"],
            balance=wallet_data["balance"],
        )

    portfolio = Portfolio(user_id=user_id, wallets=wallets)
    if user:
        portfolio.user = user
    return portfolio

