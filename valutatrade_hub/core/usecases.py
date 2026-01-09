import hashlib
import secrets
from datetime import datetime
from typing import Optional

from valutatrade_hub.core.models import User, Portfolio
from valutatrade_hub.core.utils import (
    dict_to_portfolio,
    dict_to_user,
    load_portfolios,
    load_users,
    portfolio_to_dict,
    save_portfolios,
    save_users,
    user_to_dict,
)


def create_user(username: str, password: str) -> User:
    users = load_users()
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
    save_users(users)
    return user


def get_user_by_id(user_id: int) -> Optional[User]:
    users = load_users()
    user_data = next((u for u in users if u["user_id"] == user_id), None)
    if user_data:
        return dict_to_user(user_data)
    return None


def get_user_by_username(username: str) -> Optional[User]:
    users = load_users()
    user_data = next((u for u in users if u["username"] == username), None)
    if user_data:
        return dict_to_user(user_data)
    return None


def authenticate_user(username: str, password: str) -> Optional[User]:
    user = get_user_by_username(username)
    if user and user.verify_password(password):
        return user
    return None


def update_user(user: User):
    users = load_users()
    for i, u in enumerate(users):
        if u["user_id"] == user.user_id:
            users[i] = user_to_dict(user)
            save_users(users)
            return
    raise ValueError("Пользователь не найден")


def get_portfolio_by_user_id(user_id: int) -> Optional[Portfolio]:
    portfolios = load_portfolios()
    users = load_users()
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
    portfolios = load_portfolios()
    portfolio_dict = portfolio_to_dict(portfolio)

    for i, p in enumerate(portfolios):
        if p["user_id"] == portfolio.user_id:
            portfolios[i] = portfolio_dict
            save_portfolios(portfolios)
            return

    portfolios.append(portfolio_dict)
    save_portfolios(portfolios)


def buy_currency(
    portfolio: Portfolio, currency_code: str, amount: float, price_per_unit: float
):
    usd_wallet = portfolio.get_wallet("USD")
    if not usd_wallet:
        portfolio.add_currency("USD")
        usd_wallet = portfolio.get_wallet("USD")

    total_cost = amount * price_per_unit
    if usd_wallet.balance < total_cost:
        raise ValueError("Недостаточно средств в USD кошельке")

    if currency_code not in portfolio.wallets:
        portfolio.add_currency(currency_code)

    target_wallet = portfolio.get_wallet(currency_code)
    usd_wallet.withdraw(total_cost)
    target_wallet.deposit(amount)
    save_portfolio(portfolio)


def sell_currency(
    portfolio: Portfolio, currency_code: str, amount: float, price_per_unit: float
):
    wallet = portfolio.get_wallet(currency_code)
    if not wallet:
        raise ValueError(f"Валюта {currency_code} не найдена в портфеле")

    if wallet.balance < amount:
        raise ValueError(f"Недостаточно {currency_code} для продажи")

    usd_wallet = portfolio.get_wallet("USD")
    if not usd_wallet:
        portfolio.add_currency("USD")
        usd_wallet = portfolio.get_wallet("USD")

    total_revenue = amount * price_per_unit
    wallet.withdraw(amount)
    usd_wallet.deposit(total_revenue)
    save_portfolio(portfolio)

