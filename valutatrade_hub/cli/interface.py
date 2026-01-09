from prettytable import PrettyTable

from valutatrade_hub.core.usecases import (
    authenticate_user,
    buy_currency,
    create_user,
    get_portfolio_by_user_id,
    sell_currency,
    update_user,
)
from valutatrade_hub.core.utils import get_exchange_rates


class CLIInterface:
    def __init__(self):
        self.current_user = None

    def register(self, username: str, password: str):
        try:
            user = create_user(username, password)
            print(f"Пользователь {username} успешно зарегистрирован (ID: {user.user_id})")
            return user
        except ValueError as e:
            print(f"Ошибка: {e}")
            return None

    def login(self, username: str, password: str):
        user = authenticate_user(username, password)
        if user:
            self.current_user = user
            print(f"Добро пожаловать, {username}!")
            return True
        else:
            print("Неверное имя пользователя или пароль")
            return False

    def logout(self):
        self.current_user = None
        print("Выход выполнен")

    def show_user_info(self):
        if not self.current_user:
            print("Вы не авторизованы")
            return
        info = self.current_user.get_user_info()
        print(f"ID: {info['user_id']}")
        print(f"Имя: {info['username']}")
        print(f"Дата регистрации: {info['registration_date']}")

    def change_password(self, new_password: str):
        if not self.current_user:
            print("Вы не авторизованы")
            return False
        try:
            self.current_user.change_password(new_password)
            update_user(self.current_user)
            print("Пароль успешно изменен")
            return True
        except ValueError as e:
            print(f"Ошибка: {e}")
            return False

    def show_portfolio(self):
        if not self.current_user:
            print("Вы не авторизованы")
            return
        portfolio = get_portfolio_by_user_id(self.current_user.user_id)
        if not portfolio:
            print("Портфель не найден")
            return

        table = PrettyTable()
        table.field_names = ["Валюта", "Баланс"]
        for currency_code, wallet in portfolio.wallets.items():
            table.add_row([currency_code, wallet.balance])

        print("\nВаш портфель:")
        print(table)
        total_value = portfolio.get_total_value()
        print(f"\nОбщая стоимость (USD): {total_value:.2f}")

    def add_currency(self, currency_code: str):
        if not self.current_user:
            print("Вы не авторизованы")
            return False
        try:
            portfolio = get_portfolio_by_user_id(self.current_user.user_id)
            portfolio.add_currency(currency_code)
            from valutatrade_hub.core.usecases import save_portfolio

            save_portfolio(portfolio)
            print(f"Валюта {currency_code} добавлена в портфель")
            return True
        except ValueError as e:
            print(f"Ошибка: {e}")
            return False

    def deposit(self, currency_code: str, amount: float):
        if not self.current_user:
            print("Вы не авторизованы")
            return False
        try:
            portfolio = get_portfolio_by_user_id(self.current_user.user_id)
            wallet = portfolio.get_wallet(currency_code)
            if not wallet:
                portfolio.add_currency(currency_code)
                wallet = portfolio.get_wallet(currency_code)
            wallet.deposit(amount)
            from valutatrade_hub.core.usecases import save_portfolio

            save_portfolio(portfolio)
            print(f"Пополнено {amount} {currency_code}")
            return True
        except ValueError as e:
            print(f"Ошибка: {e}")
            return False

    def withdraw(self, currency_code: str, amount: float):
        if not self.current_user:
            print("Вы не авторизованы")
            return False
        try:
            portfolio = get_portfolio_by_user_id(self.current_user.user_id)
            wallet = portfolio.get_wallet(currency_code)
            if not wallet:
                print(f"Валюта {currency_code} не найдена в портфеле")
                return False
            wallet.withdraw(amount)
            from valutatrade_hub.core.usecases import save_portfolio

            save_portfolio(portfolio)
            print(f"Снято {amount} {currency_code}")
            return True
        except ValueError as e:
            print(f"Ошибка: {e}")
            return False

    def buy(self, currency_code: str, amount: float):
        if not self.current_user:
            print("Вы не авторизованы")
            return False
        try:
            portfolio = get_portfolio_by_user_id(self.current_user.user_id)
            rates = get_exchange_rates()
            price_per_unit = rates.get(currency_code, 1.0)
            buy_currency(portfolio, currency_code, amount, price_per_unit)
            print(f"Куплено {amount} {currency_code}")
            return True
        except ValueError as e:
            print(f"Ошибка: {e}")
            return False

    def sell(self, currency_code: str, amount: float):
        if not self.current_user:
            print("Вы не авторизованы")
            return False
        try:
            portfolio = get_portfolio_by_user_id(self.current_user.user_id)
            rates = get_exchange_rates()
            price_per_unit = rates.get(currency_code, 1.0)
            sell_currency(portfolio, currency_code, amount, price_per_unit)
            print(f"Продано {amount} {currency_code}")
            return True
        except ValueError as e:
            print(f"Ошибка: {e}")
            return False

    def show_rates(self):
        rates = get_exchange_rates()
        table = PrettyTable()
        table.field_names = ["Валюта", "Курс (USD)"]
        for currency, rate in rates.items():
            table.add_row([currency, rate])
        print("\nКурсы валют:")
        print(table)

