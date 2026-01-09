# ValutaTrade Hub

Система управления портфелями валют.

## Установка

```bash
make install
```

## Использование

```bash
python main.py <команда> [аргументы]
```

## Команды

- `register <username> <password>` - регистрация нового пользователя
- `login <username> <password>` - вход в систему
- `logout` - выход из системы
- `info` - информация о текущем пользователе
- `changepass <new_password>` - изменить пароль
- `portfolio` - показать портфель
- `add <currency>` - добавить валюту в портфель
- `deposit <currency> <amount>` - пополнить баланс
- `withdraw <currency> <amount>` - снять средства
- `buy <currency> <amount>` - купить валюту
- `sell <currency> <amount>` - продать валюту
- `rates` - показать курсы валют

