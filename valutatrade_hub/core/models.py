import hashlib
import secrets
from datetime import datetime
from typing import Optional


class User:
    """Пользователь системы с приватными атрибутами и методами управления.

    Представляет пользователя системы с возможностью управления учетными данными
    и проверки пароля.
    """

    def __init__(
        self,
        user_id: int,
        username: str,
        hashed_password: str,
        salt: str,
        registration_date: datetime,
    ):
        self._user_id = user_id
        self._username = username
        self._hashed_password = hashed_password
        self._salt = salt
        self._registration_date = registration_date

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def username(self) -> str:
        return self._username

    @username.setter
    def username(self, value: str):
        if not value or not value.strip():
            raise ValueError("Имя пользователя не может быть пустым")
        self._username = value

    @property
    def hashed_password(self) -> str:
        return self._hashed_password

    @property
    def salt(self) -> str:
        return self._salt

    @property
    def registration_date(self) -> datetime:
        return self._registration_date

    def get_user_info(self) -> dict:
        """Возвращает информацию о пользователе без пароля.

        Returns:
            dict: Словарь с информацией о пользователе (user_id, username, registration_date).
        """
        return {
            "user_id": self._user_id,
            "username": self._username,
            "registration_date": self._registration_date.isoformat(),
        }

    def change_password(self, new_password: str):
        """Изменяет пароль пользователя с хешированием и генерацией новой соли.

        Args:
            new_password (str): Новый пароль пользователя.

        Raises:
            ValueError: Если пароль короче 4 символов.
        """
        if len(new_password) < 4:
            raise ValueError("Пароль должен быть не короче 4 символов")
        self._salt = secrets.token_hex(8)
        self._hashed_password = hashlib.sha256(
            (new_password + self._salt).encode()
        ).hexdigest()

    def verify_password(self, password: str) -> bool:
        """Проверяет введённый пароль на совпадение с сохранённым хешем.

        Args:
            password (str): Пароль для проверки.

        Returns:
            bool: True если пароль совпадает, False иначе.
        """
        test_hash = hashlib.sha256((password + self._salt).encode()).hexdigest()
        return test_hash == self._hashed_password


class Wallet:
    """Кошелёк пользователя для одной конкретной валюты.

    Представляет кошелёк для хранения баланса одной валюты с возможностью
    пополнения и снятия средств.
    """

    def __init__(self, currency_code: str, balance: float = 0.0):
        self.currency_code = currency_code
        self._balance = balance

    @property
    def balance(self) -> float:
        return self._balance

    @balance.setter
    def balance(self, value: float):
        if not isinstance(value, (int, float)):
            raise TypeError("Баланс должен быть числом")
        if value < 0:
            raise ValueError("Баланс не может быть отрицательным")
        self._balance = float(value)

    def deposit(self, amount: float):
        """Пополняет баланс кошелька.

        Args:
            amount (float): Сумма для пополнения.

        Raises:
            ValueError: Если сумма не является положительным числом.
        """
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительным числом")
        self._balance += float(amount)

    def withdraw(self, amount: float):
        """Снимает средства с кошелька с проверкой достаточности баланса.

        Args:
            amount (float): Сумма для снятия.

        Raises:
            ValueError: Если сумма не является положительным числом.
            InsufficientFundsError: Если баланс недостаточен для снятия.
        """
        from valutatrade_hub.core.exceptions import InsufficientFundsError

        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValueError("Сумма снятия должна быть положительным числом")
        if amount > self._balance:
            raise InsufficientFundsError(self._balance, amount, self.currency_code)
        self._balance -= float(amount)

    def get_balance_info(self) -> dict:
        """Возвращает информацию о текущем балансе.

        Returns:
            dict: Словарь с информацией о кошельке (currency_code, balance).
        """
        return {
            "currency_code": self.currency_code,
            "balance": self._balance,
        }


class Portfolio:
    """Управление всеми кошельками одного пользователя.

    Представляет портфель пользователя, содержащий все его кошельки
    с различными валютами.
    """

    def __init__(self, user_id: int, wallets: Optional[dict[str, Wallet]] = None):
        self._user_id = user_id
        self._wallets = wallets if wallets is not None else {}
        self._user: Optional[User] = None

    @property
    def user(self) -> Optional[User]:
        return self._user

    @user.setter
    def user(self, value: User):
        self._user = value

    @property
    def wallets(self) -> dict[str, Wallet]:
        return self._wallets.copy()

    @property
    def user_id(self) -> int:
        return self._user_id

    def add_currency(self, currency_code: str):
        """Добавляет новый кошелёк в портфель, если его ещё нет.

        Args:
            currency_code (str): Код валюты для добавления.

        Raises:
            ValueError: Если валюта уже существует в портфеле.
        """
        if currency_code in self._wallets:
            raise ValueError(f"Валюта {currency_code} уже существует в портфеле")
        self._wallets[currency_code] = Wallet(currency_code, 0.0)

    def get_wallet(self, currency_code: str) -> Optional[Wallet]:
        """Возвращает объект Wallet по коду валюты.

        Args:
            currency_code (str): Код валюты.

        Returns:
            Optional[Wallet]: Объект кошелька или None, если кошелёк не найден.
        """
        return self._wallets.get(currency_code)

    def get_total_value(self, base_currency: str = "USD") -> float:
        """Возвращает общую стоимость всех валют в указанной базовой валюте.

        Args:
            base_currency (str, optional): Базовая валюта для конвертации. По умолчанию "USD".

        Returns:
            float: Общая стоимость портфеля в базовой валюте.
        """
        from valutatrade_hub.core.utils import get_exchange_rate

        total = 0.0

        for currency_code, wallet in self._wallets.items():
            if currency_code == base_currency:
                total += wallet.balance
            else:
                rate = get_exchange_rate(currency_code, base_currency)
                converted = wallet.balance * rate
                total += converted

        return total

