import json
import os

# имя файла с данными
DATA_FILE = 'bank_data.json'

def load_data():
    # проверяем есть ли файл на диске
    if os.path.exists(DATA_FILE):
        # открываем на чтение, utf-8 чтобы русский текст не сломался
        # with автоматически закрывает файл после блока
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            # превращаем текст JSON в словарь Python
            data = json.load(f)
            # возвращаем сразу три значения - распакуются в main()
            return data['bank_balance'], data['savings_balance'], data['history']
    # файла нет (первый запуск) - возвращаем дефолтные значения
    return 2000, 10000, []

def save_data(bank_balance, savings_balance, history):
    # открываем на запись - если файл есть перезапишет, если нет создаст
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump({
            'bank_balance': bank_balance,
            'savings_balance': savings_balance,
            'history': history
        }, f,
        ensure_ascii=False,  # русские буквы пишутся нормально, не \u043\u0442
        indent=2)            # отступы чтобы файл был читаемым

def show_menu(bank_balance):
    # принимает bank_balance чтобы показывать актуальный баланс в заголовке
    print(f"""
Банк 'Тинькофф' | Счёт: {bank_balance} руб.
1 - пополнить счёт с копилки
2 - снять со счёта в копилку
3 - проверить баланс
4 - список транзакций
5 - пожертвовать на развитие больниц
6 - посмотреть сумму копилки
7 - выход""")

def get_amount(prompt, max_amount):
    amount = input(prompt)
    # isdigit() - защита от букв и символов
    # < 1 - защита от нуля и отрицательных
    # > max_amount - нельзя снять больше чем есть
    if not amount.isdigit() or int(amount) < 1 or int(amount) > max_amount:
        print('Ошибка: введите корректное число.')
        return None  # сигнал что ввод неверный, вызывающая функция проверит это
    return int(amount)

def deposit(bank_balance, savings_balance, history):
    # передаём savings_balance как максимум - нельзя перевести больше чем есть в копилке
    amount = get_amount(f'Сумма пополнения (макс. {savings_balance}): ', savings_balance)
    if amount is None:
        # ввод кривой - возвращаем балансы без изменений
        return bank_balance, savings_balance
    bank_balance += amount     # добавляем к счёту
    savings_balance -= amount  # вычитаем из копилки
    history.append(f'Пополнение счёта: +{amount} руб.')
    print(f'Счёт пополнен на {amount} руб. Баланс: {bank_balance} руб.')
    # возвращаем обновлённые значения - без return изменения не сохранятся в main()
    return bank_balance, savings_balance

def withdraw(bank_balance, savings_balance, history):
    # передаём bank_balance как максимум - нельзя снять больше чем есть на счёте
    amount = get_amount(f'Сумма снятия (макс. {bank_balance}): ', bank_balance)
    if amount is None:
        return bank_balance, savings_balance
    bank_balance -= amount     # вычитаем со счёта
    savings_balance += amount  # добавляем в копилку
    history.append(f'Снятие в копилку: -{amount} руб.')
    print(f'Копилка пополнена на {amount} руб. Баланс счёта: {bank_balance} руб.')
    return bank_balance, savings_balance

def donate(bank_balance, history):
    amount = get_amount(f'Сумма пожертвования (макс. {bank_balance}): ', bank_balance)
    if amount is None:
        return bank_balance
    bank_balance -= amount  # списываем со счёта
    history.append(f'Пожертвование: -{amount} руб.')
    print('Спасибо! Пожертвование принято.')
    return bank_balance

def show_history(history):
    if not history:
        print('Транзакций пока нет.')
    else:
        # enumerate начинает счётчик с 1 а не с 0
        for i, transaction in enumerate(history, start=1):
            print(f'{i}: {transaction}')

def main():
    # загружаем данные и сразу распаковываем три значения в три переменные
    bank_balance, savings_balance, history = load_data()
    print(f"Данные загружены. Счёт: {bank_balance} руб. Копилка: {savings_balance} руб.")

    while True:  # бесконечный цикл
        show_menu(bank_balance)
        operation = input('Введите число (1–7): ')

        # isdigit() защита от букв, второе условие - число должно быть от 1 до 7
        if not operation.isdigit() or not (1 <= int(operation) <= 7):
            print('Ошибка: введите число от 1 до 7.')
            continue  # пропускаем остаток итерации, возвращаемся в начало цикла

        operation = int(operation)

        if operation == 1:
            # перезаписываем балансы тем что вернула функция
            bank_balance, savings_balance = deposit(bank_balance, savings_balance, history)
        elif operation == 2:
            bank_balance, savings_balance = withdraw(bank_balance, savings_balance, history)
        elif operation == 3:
            print(f'Баланс счёта: {bank_balance} руб.')
            history.append('Проверка баланса')
        elif operation == 4:
            show_history(history)
        elif operation == 5:
            bank_balance = donate(bank_balance, history)
        elif operation == 6:
            print(f'Копилка: {savings_balance} руб.')
        elif operation == 7:
            save_data(bank_balance, savings_balance, history)
            print("Данные сохранены. Пока!")
            break  # выходим из while True

        # сохраняем после каждой операции - если программа упадёт данные не потеряются
        save_data(bank_balance, savings_balance, history)

# если запускаешь файл напрямую — main() запустится
# если импортируешь этот файл в другой — main() не запустится автоматически
if __name__ == '__main__':
    main()