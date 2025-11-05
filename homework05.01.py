from collections import UserDict
from datetime import datetime, timedelta

# -----------------------------------------------------------------
"""СУТНОСТІ"""
# -----------------------------------------------------------------

class Field:
    def __init__(self, value):
        self._value = value

    def __str__(self):
        return str(self._value)
    
    @property
    def value(self):
        return self._value
    
    @value.setter
    def value(self, new_value):
        self._value = new_value

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value):
        super().__init__(self._validate_phone(value))

    @staticmethod
    def _validate_phone(phone: str) -> str:
        cleaned_phone = ''.join(filter(str.isdigit, phone))
        if len(cleaned_phone) != 10 or not cleaned_phone.isdigit():
            raise ValueError("Номер телефону має містити рівно 10 цифр.")
        return cleaned_phone
    
    @Field.value.setter
    def value(self, new_value):
        self._value = self._validate_phone(new_value)

class Birthday(Field):
    def __init__(self, value):
        # Викликаємо перевірку та перетворення в datetime в конструкторі
        date_obj = self._validate_birthday(value)
        super().__init__(date_obj)

    @staticmethod
    def _validate_birthday(date_str: str) -> datetime.date:
        try:
            # Спроба парсингу в форматі DD.MM.YYYY
            date_obj = datetime.strptime(date_str, "%d.%m.%Y").date()
            return date_obj
        except ValueError:
            raise ValueError("Не дійсний формат дати. Повино бути 'DD.MM.YYYY' день.місяць.рік.")

    # Перевизначаємо метод __str__ для виводу дати у потрібному форматі
    def __str__(self):
        return self._value.strftime("%d.%m.%Y")
    
    @Field.value.setter
    def value(self, new_date_str):
        # Дозволяє оновити дату, застосовуючи валідацію
        self._value = self._validate_birthday(new_date_str)


class Record:
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones: list[Phone] = []
        self.birthday: Birthday | None = None # Додане поле Birthday

    def add_phone(self, phone: str):
        # Обробка валідації відбувається всередині конструктора Phone
        phone_obj = Phone(phone)
        self.phones.append(phone_obj)

    def add_birthday(self, birthday: str):
        # Обробка валідації відбувається всередині конструктора Birthday
        self.birthday = Birthday(birthday)

    # ... (Інші методи Record: remove_phone, edit_phone, find_phone залишаються без змін) ...
    def remove_phone(self, phone: str):
        initial_count = len(self.phones)
        self.phones = [p for p in self.phones if p.value != phone]
        if len(self.phones) == initial_count:
            raise ValueError(f"Телефон {phone} не знайдено в контакті {self.name}.")

    def edit_phone(self, old_phone: str, new_phone: str):
        for phone_obj in self.phones:
            if phone_obj.value == old_phone:
                phone_obj.value = new_phone # Використовує сеттер Phone з валідацією
                return
        raise ValueError(f"Старий номер телефону {old_phone} не знайдено для контакту {self.name}.")

    def find_phone(self, phone: str) -> Phone | None:
        for phone_obj in self.phones:
            if phone_obj.value == phone:
                return phone_obj
        return None

    def __str__(self):
        phone_strings = '; '.join(str(p) for p in self.phones)
        birthday_str = f", день нардження: {self.birthday}" if self.birthday else ""
        return f"Імя контакту: {self.name.value}, телефон: {phone_strings}{birthday_str}"

class AddressBook(UserDict):
    def add_record(self, record: Record):
        self.data[record.name.value] = record
        
    def find(self, name: str) -> Record | None:
        return self.data.get(name)
    
    def delete(self, name: str):
        if name in self.data:
            del self.data[name]
        else:
            raise KeyError(f"Контакт {name} не знайдено в адресній книзі.")

    def get_upcoming_birthdays(self) -> str:
        # Визначаємо часовий проміжок (наступні 7 днів)
        today = datetime.now().date()
        next_week_start = today + timedelta(days=1)
        next_week_end = today + timedelta(days=7)

        upcoming_birthdays = {}
        
        # Перевіряємо контакти
        for record in self.data.values():
            if record.birthday is None:
                continue

            # Припускаємо, що "record.birthday.value" є об'єктом "datetime.date"
            birthday_date = record.birthday.value
            
            # Дата народження цього року
            birthday_this_year = birthday_date.replace(year=today.year)

            # Перевірка, чи день народження вже відбувся цього року
            if birthday_this_year < today:
                # Переносимо на наступний рік
                birthday_this_year = birthday_date.replace(year=today.year + 1)

            # Перевірка, чи потрапляє ДН у наш проміжок (наступні 7 днів)
            if next_week_start <= birthday_this_year <= next_week_end:
                # Обробка вихідних (субота/неділя)
                day_of_week = birthday_this_year.weekday()
                
                # Якщо ДН припадає на суботу (5) або неділю (6)
                if day_of_week >= 5: # 5: субота, 6: неділя
                    # Переносимо привітання на наступний понеділок (0)
                    days_to_monday = 7 - day_of_week
                    congratulation_date = birthday_this_year + timedelta(days=days_to_monday)
                else:
                    congratulation_date = birthday_this_year

                # Зберігаємо результат
                date_str = congratulation_date.strftime("%d.%m.%Y")
                if date_str not in upcoming_birthdays:
                    upcoming_birthdays[date_str] = []
                
                upcoming_birthdays[date_str].append(record.name.value)
        
        # Форматуємо результат
        if not upcoming_birthdays:
            return "Жодного дня народження наступного тижня."

        result = "Майбутні дні народження:\n"
        # Сортуємо за датою
        sorted_dates = sorted(upcoming_birthdays.keys(), key=lambda x: datetime.strptime(x, "%d.%m.%Y"))
        
        for date_str in sorted_dates:
            names = ", ".join(upcoming_birthdays[date_str])
            result += f"🗓️ {date_str} ({datetime.strptime(date_str, '%d.%m.%Y').strftime('%A')}): {names}\n"
            
        return result.strip()


# -----------------------------------------------------------------
"""ІНТЕГРАЦІЯ У БОТ (на основі наданого 'homework03.04.py')"""
# -----------------------------------------------------------------

# Ініціалізація "AddressBook"
book = AddressBook()

def input_error(func):
    def inner(*args, **kwargs) -> str:
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            # Обробка для add/change/add-birthday, коли не вистачає аргументів або невірний формат
            if "не хватає значень" in str(e):
                return "Вкажіть ім'я і телефон та дату народження, будь ласка."
            return str(e)
        except KeyError:
            # Обробка для phone/change, коли ім'я не знайдено
            return "Контакт не знайдено."
        except IndexError:
            # Обробка, коли не передано жодного аргументу
            return "Введіть імя користувача."
        except Exception as e:
            return f"Сталася неочікуваня помилка: {e}"
    return inner

def parse_input(user_input: str) -> tuple[str, list[str]]:
    try:
        cmd, *args = user_input.split()
        cmd = cmd.strip().lower()
        return cmd, args
    except ValueError:
        return "", []

# -----------------------------------------------------------------
"""ФУНКЦІЇ-ОБРОБНИКИ КОМАНД (Handlers) - АДАПТОВАНІ"""
# -----------------------------------------------------------------

@input_error
def add_contact(args: list[str]) -> str:
    if len(args) < 2:
        raise ValueError("не хватає значень") # Для коректної обробки декоратором
        
    name, phone = args[0].capitalize(), args[1]
    
    try:
        # Створюємо новий запис та додаємо телефон
        record = Record(name)
        record.add_phone(phone)
        book.add_record(record)
        return "Контакт додано."
    except ValueError as e:
        # Обробка помилки валідації телефону
        return f"Помилка додавання контакту: {e}"


@input_error
def change_contact(args: list[str]) -> str:
    if len(args) < 2:
        raise ValueError("не хватає значень") 

    name, new_phone = args[0].capitalize(), args[1]
    
    record = book.find(name)
    if not record:
        raise KeyError # Обробка: "Контакт не знайдено."
    
    record.add_phone(new_phone)
    return "Контакт оновлено. Додано новий контакт."

@input_error
def show_phone(args: list[str]) -> str:
    if not args:
        raise IndexError
        
    name = args[0].capitalize()
    
    record = book.find(name)
    if not record:
        raise KeyError
    
    # Повертаємо рядок, що містить ім'я та всі телефони
    return str(record)

def show_all() -> str:
    if not book.data:
        return "Контакти відсутні."
    
    result = "Усі контакти:\n"
    # Для красивого виводу
    max_name_len = max((len(name) for name in book.data.keys()), default=0) 
    
    # Сортуємо за іменем для послідовного виводу
    sorted_records = sorted(book.data.values(), key=lambda r: r.name.value)
    
    for record in sorted_records:
        phone_strings = '; '.join(str(p) for p in record.phones)
        birthday_str = f" | DR: {record.birthday}" if record.birthday else ""
        result += f"{record.name.value:<{max_name_len}} : {phone_strings}{birthday_str}\n"
        
    return result.strip()

@input_error
def add_birthday(args: list[str]) -> str:
    if len(args) < 2:
        raise ValueError("не хватає значеннь") 
    
    name, date_str = args[0].capitalize(), args[1]
    
    record = book.find(name)
    if not record:
        raise KeyError 
    
    # Використовуємо метод Record.add_birthday, який має валідацію
    record.add_birthday(date_str)
    return f"День народження {name} додано/оновлено."

def show_birthdays() -> str:
    return book.get_upcoming_birthdays()

# -----------------------------------------------------------------
"""ОСНОВНИЙ ЦИКЛ БОТА"""
# -----------------------------------------------------------------

def main():
    print("Ласкаво просимо до бота помічника! (версія AddressBook Bot)")
    
    while True:
        user_input = input("Enter a command: ").strip()
        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args))

        elif command == "change":
            print(change_contact(args))

        elif command == "phone":
            print(show_phone(args))
        
        elif command == "add-birthday":
            print(add_birthday(args))
            
        elif command == "birthdays":
            print(show_birthdays())

        elif command == "all":
            print(show_all())

        else:
            print("Invalid command.")

if __name__ == "__main__":
    # Демонстрація роботи з датами
    # Створення тестових даних для демонстрації "birthdays"
    book.add_record(Record("Джон"))
    book.find("Джон").add_phone("1112223333")
    book.find("Джон").add_birthday("10.11.1990") # ДН у листопаді 

    # Контакт, у якого ДН наступної суботи/неділі (для тесту перенесення на понеділок)
    # Припустимо сьогодні 05.11.2025 (Середа)
    # ДН має бути 08.11 (Субота) або 09.11 (Неділя)
    saturday_next_week = (datetime.now().date() + timedelta(days=(5 - datetime.now().weekday() + 7) % 7)).strftime("%d.%m.%Y")
    
    book.add_record(Record("Вихідні"))
    book.find("Вихідні").add_phone("9999999999")
    try:
        # Додаємо ДН на наступну суботу
        book.find("Вихдні").add_birthday(saturday_next_week)
    except ValueError:
        # Якщо дата валідна, але не потрапляє у тиждень через поточний день, ігноруємо
        pass 
        
    main()
    
    
    
    
    