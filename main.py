import sys

from valutatrade_hub.cli.interface import CLIInterface


def main():
    cli = CLIInterface()

    if len(sys.argv) < 2:
        print("Использование: python main.py <команда> [аргументы]")
        print("Команды:")
        print("  register <username> <password> - регистрация")
        print("  login <username> <password> - вход")
        print("  logout - выход")
        print("  info - информация о пользователе")
        print("  changepass <new_password> - изменить пароль")
        print("  portfolio - показать портфель")
        print("  add <currency> - добавить валюту")
        print("  deposit <currency> <amount> - пополнить")
        print("  withdraw <currency> <amount> - снять")
        print("  buy <currency> <amount> - купить валюту")
        print("  sell <currency> <amount> - продать валюту")
        print("  rates - показать курсы")
        return

    command = sys.argv[1]

    if command == "register":
        if len(sys.argv) != 4:
            print("Использование: register <username> <password>")
            return
        cli.register(sys.argv[2], sys.argv[3])

    elif command == "login":
        if len(sys.argv) != 4:
            print("Использование: login <username> <password>")
            return
        cli.login(sys.argv[2], sys.argv[3])

    elif command == "logout":
        cli.logout()

    elif command == "info":
        cli.show_user_info()

    elif command == "changepass":
        if len(sys.argv) != 3:
            print("Использование: changepass <new_password>")
            return
        cli.change_password(sys.argv[2])

    elif command == "portfolio":
        cli.show_portfolio()

    elif command == "add":
        if len(sys.argv) != 3:
            print("Использование: add <currency>")
            return
        cli.add_currency(sys.argv[2])

    elif command == "deposit":
        if len(sys.argv) != 4:
            print("Использование: deposit <currency> <amount>")
            return
        try:
            amount = float(sys.argv[3])
            cli.deposit(sys.argv[2], amount)
        except ValueError:
            print("Ошибка: сумма должна быть числом")

    elif command == "withdraw":
        if len(sys.argv) != 4:
            print("Использование: withdraw <currency> <amount>")
            return
        try:
            amount = float(sys.argv[3])
            cli.withdraw(sys.argv[2], amount)
        except ValueError:
            print("Ошибка: сумма должна быть числом")

    elif command == "buy":
        if len(sys.argv) != 4:
            print("Использование: buy <currency> <amount>")
            return
        try:
            amount = float(sys.argv[3])
            cli.buy(sys.argv[2], amount)
        except ValueError:
            print("Ошибка: сумма должна быть числом")

    elif command == "sell":
        if len(sys.argv) != 4:
            print("Использование: sell <currency> <amount>")
            return
        try:
            amount = float(sys.argv[3])
            cli.sell(sys.argv[2], amount)
        except ValueError:
            print("Ошибка: сумма должна быть числом")

    elif command == "rates":
        cli.show_rates()

    else:
        print(f"Неизвестная команда: {command}")


if __name__ == "__main__":
    main()

