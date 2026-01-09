import json
from datetime import datetime
from pathlib import Path

from valutatrade_hub.core.models import User, Wallet, Portfolio


BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / "data"
USERS_FILE = DATA_DIR / "users.json"
PORTFOLIOS_FILE = DATA_DIR / "portfolios.json"
RATES_FILE = DATA_DIR / "rates.json"


def load_users() -> list[dict]:
    if not USERS_FILE.exists():
        return []
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users: list[dict]):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def load_portfolios() -> list[dict]:
    if not PORTFOLIOS_FILE.exists():
        return []
    with open(PORTFOLIOS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_portfolios(portfolios: list[dict]):
    with open(PORTFOLIOS_FILE, "w", encoding="utf-8") as f:
        json.dump(portfolios, f, indent=2, ensure_ascii=False)


def load_rates() -> dict:
    if not RATES_FILE.exists():
        return {}
    with open(RATES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_rates(rates: dict):
    with open(RATES_FILE, "w", encoding="utf-8") as f:
        json.dump(rates, f, indent=2, ensure_ascii=False)


def get_exchange_rates() -> dict:
    rates = load_rates()
    if not rates:
        rates = {
            "USD": 1.0,
            "EUR": 1.1,
            "BTC": 45000.0,
            "RUB": 0.011,
        }
        save_rates(rates)
    return rates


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

