from valutatrade_hub.core.exceptions import (
    ApiRequestError,
    CurrencyNotFoundError,
    InsufficientFundsError,
)
from valutatrade_hub.core.token_manager import (
    clear_token,
    generate_token,
    get_authenticated_username,
    save_token_to_env,
)
from valutatrade_hub.core.usecases import (
    authenticate_user,
    buy_currency,
    create_user,
    get_portfolio_by_user_id,
    get_rate as get_rate_usecase,
    get_user_by_username,
    sell_currency,
    withdrawal,
)
from valutatrade_hub.core.utils import get_exchange_rate
from valutatrade_hub.parser_service.config import ParserConfig
from valutatrade_hub.parser_service.storage import RatesStorage
from valutatrade_hub.parser_service.updater import RatesUpdater


class CLIInterface:
    def __init__(self):
        pass

    def register(self, username: str, password: str):
        if not username or not username.strip():
            print("Имя пользователя не может быть пустым")
            return None

        if len(password) < 4:
            print("Пароль должен быть не короче 4 символов")
            return None

        try:
            user = create_user(username, password)
            print(f"Пользователь '{username}' зарегистрирован (id={user.user_id}). Войдите: login --username {username} --password ****")
            return user
        except ValueError as e:
            if "уже существует" in str(e):
                print(f"Имя пользователя '{username}' уже занято")
            else:
                print(f"Ошибка: {e}")
            return None

    def login(self, username: str, password: str):
        user = authenticate_user(username, password)
        if user:
            token = generate_token(username)
            save_token_to_env(token)
            print(f"Вы вошли как '{username}'")
            return True
        else:
            user_exists = False
            if get_user_by_username(username):
                user_exists = True

            if user_exists:
                print("Неверный пароль")
            else:
                print(f"Пользователь '{username}' не найден")
            return False

    def logout(self):
        username = get_authenticated_username()
        if username:
            clear_token()
            print(f"Вы вышли из системы (пользователь '{username}')")
        else:
            print("Вы не авторизованы")

    def show_portfolio(self, base_currency: str = "USD"):
        username = get_authenticated_username()
        if not username:
            print("Сначала выполните login")
            return

        user = get_user_by_username(username)
        if not user:
            print("Пользователь не найден")
            return

        portfolio = get_portfolio_by_user_id(user.user_id)
        if not portfolio or not portfolio.wallets:
            print("Портфель пуст")
            return

        base_upper = base_currency.upper()
        try:
            from valutatrade_hub.core.currencies import get_currency
            get_currency(base_upper)
        except CurrencyNotFoundError:
            print(f"Неизвестная базовая валюта '{base_currency}'")
            return

        print(f"Портфель пользователя '{username}' (база: {base_upper}):")

        total = 0.0
        for currency_code, wallet in portfolio.wallets.items():
            if currency_code == base_upper:
                value = wallet.balance
            else:
                rate = get_exchange_rate(currency_code, base_upper)
                value = wallet.balance * rate
            total += value
            print(f"- {currency_code}: {wallet.balance:.4f}  → {value:.2f} {base_upper}")

        print("---------------------------------")
        print(f"ИТОГО: {total:,.2f} {base_upper}")

    def buy(self, currency: str, amount: float):
        username = get_authenticated_username()
        if not username:
            print("Сначала выполните login")
            return False

        user = get_user_by_username(username)
        if not user:
            print("Пользователь не найден")
            return False

        if not isinstance(amount, (int, float)) or amount <= 0:
            print("'amount' должен быть положительным числом")
            return False

        try:
            result = buy_currency(user.user_id, currency, amount)
            old_balance = result.get("old_balance", 0.0)
            new_balance = old_balance + amount

            print(f"Покупка выполнена: {result['amount']:.4f} {result['currency']} по курсу {result['rate']:.2f} USD/{result['currency']}")
            print("Изменения в портфеле:")
            print(f"- {result['currency']}: было {old_balance:.4f} → стало {new_balance:.4f}")
            
            if "old_usd_balance" in result:
                print(f"- USD: было {result['old_usd_balance']:.4f} → стало {result['new_usd_balance']:.4f}")
            
            print(f"Оценочная стоимость покупки: {result['cost_usd']:,.2f} USD")
            return True
        except InsufficientFundsError as e:
            print(str(e))
            return False
        except CurrencyNotFoundError as e:
            print(str(e))
            print("Используйте команду get-rate для просмотра доступных валют")
            return False
        except ApiRequestError as e:
            print(str(e))
            print("Повторите попытку позже")
            return False
        except ValueError as e:
            print(f"Ошибка: {e}")
            return False

    def sell(self, currency: str, amount: float):
        username = get_authenticated_username()
        if not username:
            print("Сначала выполните login")
            return False

        user = get_user_by_username(username)
        if not user:
            print("Пользователь не найден")
            return False

        if not isinstance(amount, (int, float)) or amount <= 0:
            print("'amount' должен быть положительным числом")
            return False

        try:
            result = sell_currency(user.user_id, currency, amount)
            old_balance = result.get("old_balance", 0.0)
            new_balance = old_balance - result["amount"]

            print(f"Продажа выполнена: {result['amount']:.4f} {result['currency']} по курсу {result['rate']:.2f} USD/{result['currency']}")
            print("Изменения в портфеле:")
            print(f"- {result['currency']}: было {old_balance:.4f} → стало {new_balance:.4f}")
            
            if "old_usd_balance" in result:
                print(f"- USD: было {result['old_usd_balance']:.4f} → стало {result['new_usd_balance']:.4f}")
            
            print(f"Оценочная выручка: {result['revenue_usd']:.2f} USD")
            return True
        except InsufficientFundsError as e:
            print(str(e))
            return False
        except CurrencyNotFoundError as e:
            print(str(e))
            print("У вас нет кошелька для этой валюты. Добавьте валюту: она создаётся автоматически при первой покупке.")
            return False
        except ApiRequestError as e:
            print(str(e))
            print("Повторите попытку позже")
            return False
        except ValueError as e:
            print(f"Ошибка: {e}")
            return False

    def withdrawal(self, amount: float):
        username = get_authenticated_username()
        if not username:
            print("Сначала выполните login")
            return False

        user = get_user_by_username(username)
        if not user:
            print("Пользователь не найден")
            return False

        if not isinstance(amount, (int, float)) or amount <= 0:
            print("'amount' должен быть положительным числом")
            return False

        try:
            result = withdrawal(user.user_id, amount)
            print(f"Пополнение выполнено: {result['amount']:.2f} USD")
            print("Изменения в портфеле:")
            print(f"- USD: было {result['old_balance']:.4f} → стало {result['new_balance']:.4f}")
            return True
        except ValueError as e:
            print(f"Ошибка: {e}")
            return False

    def get_rate(self, from_currency: str, to_currency: str):
        try:
            result = get_rate_usecase(from_currency, to_currency)
            from_upper = result["from"]
            to_upper = result["to"]
            rate = result["rate"]
            updated_at = result["updated_at"]

            try:
                from datetime import datetime
                dt = datetime.fromisoformat(updated_at)
                time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            except Exception:
                time_str = updated_at

            reverse_rate = get_exchange_rate(to_upper, from_upper)

            print(f"Курс {from_upper}→{to_upper}: {rate:.8f} (обновлено: {time_str})")
            print(f"Обратный курс {to_upper}→{from_upper}: {reverse_rate:.2f}")
        except CurrencyNotFoundError as e:
            print(str(e))
            print("Используйте команду get-rate для просмотра доступных валют или help get-rate")
        except ApiRequestError as e:
            print(str(e))
            print("Повторите попытку позже / проверить сеть")

    def update_rates(self, source: str = None):
        try:
            config = ParserConfig()
            storage = RatesStorage(config.RATES_FILE_PATH, config.HISTORY_FILE_PATH)
            updater = RatesUpdater(config, storage)

            result = updater.run_update(source)

            if result.get("errors"):
                print("Update completed with errors. Check logs/actions.log for details.")
                for error in result["errors"]:
                    print(f"  - {error}")
            else:
                rates_count = result.get("rates_count", 0)
                last_refresh = result.get("last_refresh", "N/A")
                print(f"Update successful. Total rates updated: {rates_count}. Last refresh: {last_refresh}")

            return True
        except ApiRequestError as e:
            print(f"Error updating rates: {str(e)}")
            return False
        except Exception as e:
            print(f"Unexpected error: {str(e)}")
            return False

    def show_rates(self, currency: str = None, top: int = None, base: str = None):
        try:
            config = ParserConfig()
            storage = RatesStorage(config.RATES_FILE_PATH, config.HISTORY_FILE_PATH)
            rates_data = storage.load_rates()

            pairs = rates_data.get("pairs", {})
            last_refresh = rates_data.get("last_refresh")

            if not pairs:
                print("Локальный кеш курсов пуст. Выполните 'update-rates', чтобы загрузить данные.")
                return

            if last_refresh:
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(last_refresh.replace("Z", "+00:00"))
                    time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
                except Exception:
                    time_str = last_refresh
            else:
                time_str = "Unknown"

            filtered_pairs = {}

            if currency:
                currency_upper = currency.upper()
                for pair_key, rate_info in pairs.items():
                    if pair_key.startswith(f"{currency_upper}_") or pair_key.endswith(f"_{currency_upper}"):
                        filtered_pairs[pair_key] = rate_info

                if not filtered_pairs:
                    print(f"Курс для '{currency}' не найден в кеше.")
                    return
            else:
                filtered_pairs = pairs

            if base:
                base_upper = base.upper()
                converted_pairs = {}
                for pair_key, rate_info in filtered_pairs.items():
                    parts = pair_key.split("_")
                    if len(parts) == 2:
                        from_curr, to_curr = parts
                        if to_curr == "USD":
                            rate = rate_info["rate"]
                            if base_upper != "USD":
                                base_rate = get_exchange_rate(base_upper, "USD")
                                if base_rate > 0:
                                    converted_rate = rate / base_rate
                                    new_pair = f"{from_curr}_{base_upper}"
                                    converted_pairs[new_pair] = {
                                        "rate": converted_rate,
                                        "updated_at": rate_info.get("updated_at"),
                                        "source": rate_info.get("source"),
                                    }
                filtered_pairs = converted_pairs

            sorted_pairs = sorted(filtered_pairs.items())

            if top:
                rate_values = [(k, v["rate"]) for k, v in sorted_pairs]
                rate_values.sort(key=lambda x: x[1], reverse=True)
                sorted_pairs = [(k, filtered_pairs[k]) for k, _ in rate_values[:top]]

            print(f"Rates from cache (updated at {time_str}):")
            for pair_key, rate_info in sorted_pairs:
                rate = rate_info["rate"]
                print(f"- {pair_key}: {rate:.2f}")

        except Exception as e:
            print(f"Error showing rates: {str(e)}")
