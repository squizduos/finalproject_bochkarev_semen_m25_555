import sys

from valutatrade_hub.cli.interface import CLIInterface
from valutatrade_hub.logging_config import setup_logging

setup_logging()


def parse_args(args):
    result = {}
    i = 0
    while i < len(args):
        if args[i].startswith("--"):
            key = args[i][2:]
            if i + 1 < len(args) and not args[i + 1].startswith("--"):
                result[key] = args[i + 1]
                i += 2
            else:
                result[key] = True
                i += 1
        else:
            i += 1
    return result


def main():
    cli = CLIInterface()

    if len(sys.argv) < 2:
        print("Использование: python main.py <команда> [аргументы]")
        print("Команды:")
        print("  register --username <str> --password <str>")
        print("  login --username <str> --password <str>")
        print("  logout")
        print("  show-portfolio [--base <str>]")
        print("  buy --currency <str> --amount <float>")
        print("  sell --currency <str> --amount <float>")
        print("  withdrawal --amount <float>")
        print("  get-rate --from <str> --to <str>")
        print("  update-rates [--source <str>]")
        print("  show-rates [--currency <str>] [--top <int>] [--base <str>]")
        return

    command = sys.argv[1]
    args = parse_args(sys.argv[2:])

    if command == "register":
        if "username" not in args or "password" not in args:
            print("Использование: register --username <str> --password <str>")
            return
        cli.register(args["username"], args["password"])

    elif command == "login":
        if "username" not in args or "password" not in args:
            print("Использование: login --username <str> --password <str>")
            return
        cli.login(args["username"], args["password"])

    elif command == "logout":
        cli.logout()

    elif command == "show-portfolio":
        base = args.get("base", "USD")
        cli.show_portfolio(base)

    elif command == "buy":
        if "currency" not in args or "amount" not in args:
            print("Использование: buy --currency <str> --amount <float>")
            return
        try:
            amount = float(args["amount"])
            cli.buy(args["currency"], amount)
        except ValueError:
            print("Ошибка: amount должен быть числом")

    elif command == "sell":
        if "currency" not in args or "amount" not in args:
            print("Использование: sell --currency <str> --amount <float>")
            return
        try:
            amount = float(args["amount"])
            cli.sell(args["currency"], amount)
        except ValueError:
            print("Ошибка: amount должен быть числом")

    elif command == "withdrawal":
        if "amount" not in args:
            print("Использование: withdrawal --amount <float>")
            return
        try:
            amount = float(args["amount"])
            cli.withdrawal(amount)
        except ValueError:
            print("Ошибка: amount должен быть числом")

    elif command == "get-rate":
        if "from" not in args or "to" not in args:
            print("Использование: get-rate --from <str> --to <str>")
            return
        cli.get_rate(args["from"], args["to"])

    elif command == "update-rates":
        source = args.get("source")
        cli.update_rates(source)

    elif command == "show-rates":
        currency = args.get("currency")
        top = args.get("top")
        base = args.get("base")

        top_int = None
        if top:
            try:
                top_int = int(top)
            except ValueError:
                print("Ошибка: top должен быть числом")
                return

        cli.show_rates(currency, top_int, base)

    else:
        print(f"Неизвестная команда: {command}")


if __name__ == "__main__":
    main()
