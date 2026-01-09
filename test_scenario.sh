#!/bin/bash

echo "=== ValutaTrade Hub - Полный сценарий тестирования ==="
echo ""

echo "1. Регистрация нового пользователя"
python main.py register --username alice --password mypass123
echo ""

echo "2. Попытка регистрации с тем же именем (должна быть ошибка)"
python main.py register --username alice --password anotherpass
echo ""

echo "3. Вход в систему"
python main.py login --username alice --password mypass123
echo ""

echo "4. Попытка входа с неверным паролем (должна быть ошибка)"
python main.py login --username alice --password wrongpass
echo ""

echo "5. Обновление курсов валют из всех источников"
python main.py update-rates
echo ""

echo "6. Обновление курсов только из CoinGecko"
python main.py update-rates --source coingecko
echo ""

echo "7. Просмотр всех курсов"
python main.py show-rates
echo ""

echo "8. Просмотр топ-3 самых дорогих валют"
python main.py show-rates --top 3
echo ""

echo "9. Просмотр курса конкретной валюты"
python main.py show-rates --currency BTC
echo ""

echo "10. Получение курса пары валют"
python main.py get-rate --from USD --to BTC
echo ""

echo "11. Просмотр портфеля (должен быть пуст)"
python main.py show-portfolio
echo ""

echo "12. Покупка BTC (должна быть ошибка - нет USD)"
python main.py buy --currency BTC --amount 0.05
echo ""

echo "13. Пополнение USD кошелька через покупку USD (создаст кошелек)"
python main.py buy --currency USD --amount 1000
echo ""

echo "14. Покупка BTC"
python main.py buy --currency BTC --amount 0.05
echo ""

echo "15. Покупка ETH"
python main.py buy --currency ETH --amount 1.0
echo ""

echo "16. Просмотр портфеля после покупок"
python main.py show-portfolio
echo ""

echo "17. Просмотр портфеля в EUR"
python main.py show-portfolio --base EUR
echo ""

echo "18. Попытка продажи больше, чем есть (должна быть ошибка)"
python main.py sell --currency BTC --amount 1.0
echo ""

echo "19. Продажа части BTC"
python main.py sell --currency BTC --amount 0.02
echo ""

echo "20. Просмотр портфеля после продажи"
python main.py show-portfolio
echo ""

echo "21. Получение курса EUR к USD"
python main.py get-rate --from EUR --to USD
echo ""

echo "22. Попытка получить курс неизвестной валюты (должна быть ошибка)"
python main.py get-rate --from XYZ --to USD
echo ""

echo "23. Попытка покупки с отрицательной суммой (должна быть ошибка)"
python main.py buy --currency BTC --amount -0.01
echo ""

echo "24. Финальный просмотр портфеля"
python main.py show-portfolio
echo ""

echo "=== Тестирование завершено ==="

