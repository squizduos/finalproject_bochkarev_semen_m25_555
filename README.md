# ValutaTrade Hub

Система управления портфелями валют с поддержкой криптовалют и фиатных валют.

## Описание

ValutaTrade Hub - это консольное приложение для управления портфелями валют. Система позволяет пользователям регистрироваться, создавать портфели, покупать и продавать валюты, отслеживать курсы в реальном времени через интеграцию с внешними API (CoinGecko для криптовалют и ExchangeRate-API для фиатных валют).

## Структура проекта

```
finalproject_bochkarev_semen_m25_555/
├── data/
│   ├── users.json              # пользователи системы
│   ├── portfolios.json         # портфели и кошельки
│   ├── rates.json              # текущие курсы валют (кеш)
│   └── exchange_rates.json     # история курсов (Parser Service)
├── logs/
│   └── actions.log             # логи операций
├── valutatrade_hub/
│   ├── core/                   # бизнес-логика
│   │   ├── models.py           # модели User, Wallet, Portfolio
│   │   ├── usecases.py         # бизнес-логика операций
│   │   ├── utils.py            # утилиты и валидации
│   │   ├── currencies.py       # иерархия валют (Currency, FiatCurrency, CryptoCurrency)
│   │   └── exceptions.py       # пользовательские исключения
│   ├── infra/                  # инфраструктура
│   │   ├── settings.py          # Singleton SettingsLoader
│   │   └── database.py         # Singleton DatabaseManager
│   ├── parser_service/         # сервис парсинга курсов
│   │   ├── config.py           # конфигурация API
│   │   ├── api_clients.py      # клиенты для CoinGecko и ExchangeRate-API
│   │   ├── updater.py          # координатор обновления курсов
│   │   ├── storage.py          # работа с файлами курсов
│   │   └── scheduler.py        # планировщик обновлений
│   ├── cli/
│   │   └── interface.py        # CLI интерфейс
│   ├── logging_config.py       # настройка логирования
│   └── decorators.py           # декоратор @log_action
├── main.py                     # точка входа
├── Makefile                    # команды сборки
├── pyproject.toml              # конфигурация Poetry
└── README.md                   # документация
```

## Установка

### Требования

- Python 3.11 или выше
- Poetry (менеджер зависимостей)

### Шаги установки

1. Клонируйте репозиторий или распакуйте проект
2. Установите зависимости:

```bash
make install
```

или

```bash
poetry install
```

## Запуск

### Основной способ

```bash
make project
```

или

```bash
poetry run project
```

или

```bash
python main.py <команда> [аргументы]
```

## Команды CLI

### Аутентификация

#### Регистрация
```bash
python main.py register --username alice --password 1234
```

#### Вход
```bash
python main.py login --username alice --password 1234
```

### Работа с портфелем

#### Показать портфель
```bash
python main.py show-portfolio [--base USD]
```

#### Купить валюту
```bash
python main.py buy --currency BTC --amount 0.05
```

#### Продать валюту
```bash
python main.py sell --currency BTC --amount 0.05
```

### Курсы валют

#### Получить курс пары валют
```bash
python main.py get-rate --from USD --to BTC
```

#### Обновить курсы из API
```bash
python main.py update-rates [--source coingecko|exchangerate]
```

#### Показать курсы из кеша
```bash
python main.py show-rates [--currency BTC] [--top 5] [--base USD]
```

## Parser Service

Parser Service отвечает за получение актуальных курсов валют из внешних API и обновление локального кеша.

### Настройка API ключей

Для ExchangeRate-API ключ можно задать через переменную окружения:

```bash
export EXCHANGERATE_API_KEY="ваш_ключ"
```

Или использовать дефолтный ключ (ограниченный тариф).

### Обновление курсов

Курсы обновляются вручную командой `update-rates` или автоматически через планировщик (scheduler.py).

### Кеш и TTL

- `data/rates.json` - текущий кеш курсов (используется Core Service)
- `data/exchange_rates.json` - история всех обновлений
- TTL кеша настраивается в `infra/settings.py` (по умолчанию 300 секунд)

Если кеш устарел, система предложит обновить курсы.

## Логирование

Все операции логируются в `logs/actions.log` с ротацией файлов. Логи включают:
- Время операции
- Тип операции (BUY, SELL, REGISTER, LOGIN)
- Параметры (пользователь, валюта, сумма)
- Результат (OK/ERROR)
- Ошибки при их возникновении

## Обработка ошибок

Система использует доменные исключения:
- `InsufficientFundsError` - недостаточно средств
- `CurrencyNotFoundError` - неизвестная валюта
- `ApiRequestError` - ошибка при обращении к внешнему API

Все исключения обрабатываются в CLI с понятными сообщениями для пользователя.

## Разработка

### Линтинг

```bash
make lint
```

### Сборка пакета

```bash
make build
```

### Установка локального пакета

```bash
make package-install
```

## Примеры использования

### Полный цикл работы

1. Регистрация пользователя:
```bash
python main.py register --username alice --password mypass123
```

2. Вход в систему:
```bash
python main.py login --username alice --password mypass123
```

3. Обновление курсов:
```bash
python main.py update-rates
```

4. Покупка валюты:
```bash
python main.py buy --currency BTC --amount 0.05
```

5. Просмотр портфеля:
```bash
python main.py show-portfolio
```

6. Продажа валюты:
```bash
python main.py sell --currency BTC --amount 0.02
```

7. Просмотр курсов:
```bash
python main.py show-rates --top 3
```

## Поддерживаемые валюты

### Фиатные валюты
- USD (US Dollar)
- EUR (Euro)
- RUB (Russian Ruble)
- GBP (British Pound)

### Криптовалюты
- BTC (Bitcoin)
- ETH (Ethereum)
- SOL (Solana)

## Демонстрация

[![asciicast](https://asciinema.org/a/SlLSaTpZpPYNRsRY.svg)](https://asciinema.org/a/SlLSaTpZpPYNRsRY)
