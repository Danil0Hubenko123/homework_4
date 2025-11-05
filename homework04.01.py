from collections import UserDict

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
    # Ім'я - обов'язкове поле, успадковує функціонал від "Field"
    pass

class Phone(Field):
    def __init__(self, value):
        # Викликаємо валідацію в сеттері
        super().__init__(self._validate_phone(value))

    @staticmethod
    def _validate_phone(phone: str) -> str:
        # Видаляємо всі символи, крім цифр, для більш гнучкої валідації
        cleaned_phone = ''.join(filter(str.isdigit, phone))
        
        if len(cleaned_phone) != 10 or not cleaned_phone.isdigit():
            raise ValueError("Номер телефону має містити рівно 10 цифр.")
        return cleaned_phone
    
    @Field.value.setter
    def value(self, new_value):
        # Перевизначаємо сетер, щоб завжди викликати валідацію
        self._value = self._validate_phone(new_value)

class Record:
    def __init__(self, name: str):
        # Зберігання об'єкта "Name2
        self.name = Name(name)
        # Зберігання списку об'єктів "Phone"
        self.phones: list[Phone] = []

    def add_phone(self, phone: str):
        try:
            phone_obj = Phone(phone)
            self.phones.append(phone_obj)
        except ValueError as e:
            print(f"Помилка додавання телефону для {self.name}: {e}")

    def remove_phone(self, phone: str):
        initial_count = len(self.phones)
        # Створюємо новий список без телефону, який потрібно видалити
        # Порівнюємо значення "_value" об'єктів "Phone"
        self.phones = [p for p in self.phones if p.value != phone]
        
        if len(self.phones) == initial_count:
            raise ValueError(f"Телефон {phone} не знайдено контакту {self.name}.")

    def edit_phone(self, old_phone: str, new_phone: str):
        # Знаходимо об'єкт "Phone" для редагування
        for phone_obj in self.phones:
            if phone_obj.value == old_phone:
                try:
                    # Встановлюємо нове значення через сеттер, який має валідацію
                    phone_obj.value = new_phone
                    return
                except ValueError as e:
                    # Якщо валідація нового номеру не пройде
                    raise ValueError(f"Помилка оновлення телефону: {e}")
        
        # Якщо старий телефон не знайдено
        raise ValueError(f"Старий номер телефону {old_phone} не знайдено для контакту {self.name}.")

    def find_phone(self, phone: str) -> Phone | None:
        for phone_obj in self.phones:
            if phone_obj.value == phone:
                return phone_obj
        return None # Якщо телефон не знайдено

    def __str__(self):
        phone_strings = '; '.join(str(p) for p in self.phones)
        return f"Контактний номер: {self.name.value}, телефон: {phone_strings}"

class AddressBook(UserDict):
    def add_record(self, record: Record):
        # Ключем є ім'я (рядок) контакту, значенням - об'єкт "Record"
        self.data[record.name.value] = record
        
    def find(self, name: str) -> Record | None:
        # Пошук відбувається за ключем у словнику
        return self.data.get(name)
    
    def delete(self, name: str):
        if name in self.data:
            del self.data[name]
        else:
            raise KeyError(f"Контакт {name} не знайдено.")

# -----------------------------------------------------------------
"""ПРИКЛАД ВИКОНАННЯ"""
# -----------------------------------------------------------------

def run_example():
    print("--- Запуск демонстрації ---")
    
    # Створення нової адресної книги
    book = AddressBook()
    
    # Створення запису для Джон
    john_record = Record("Джон")
    john_record.add_phone("1234567890")
    john_record.add_phone("5555555555")
    # Спроба додати невалідний номер
    john_record.add_phone("12345") 
    
    # Додавання запису Джон до адресної книги
    book.add_record(john_record)
    
    # Створення та додавання нового запису для Джон
    jane_record = Record("Джон")
    jane_record.add_phone("9876543210")
    book.add_record(jane_record)
    
    print("\n--- Усі записи у книзі ---")
    # Виведення всіх записів у книзі
    for record in book.data.values():
        print(record)

    # Знаходження та редагування телефону для Джон
    john = book.find("Джон")
    if john:
        try:
            john.edit_phone("1234567890", "1112223333")
            print(f"\n--- Оновлений запис Джон ---")
            print(john) # Виведення: Контактний телефон: Джон, телефон: 1112223333; 5555555555
            
            # Спроба редагувати неіснуючий телефон
            try:
                john.edit_phone("9999999999", "0000000000")
            except ValueError as e:
                print(f"Помилка редагування: {e}")
                
            # Спроба редагувати на невалідний телефон
            try:
                john.edit_phone("5555555555", "111")
            except ValueError as e:
                print(f"Помилка редагування: {e}")

        except ValueError as e:
            print(f"Помилка при редагуванні Джон: {e}")


    # Пошук конкретного телефону у записі Джон
    found_phone = john.find_phone("5555555555")
    if found_phone:
        print(f"\n--- Результат пошуку телефону ---")
        print(f"{john.name}: {found_phone}")  # Виведення: Джон: 5555555555
        
    # Видалення запису Джон
    try:
        book.delete("Джон")
        print("\nЗапис Джон видалено.")
    except KeyError as e:
        print(e)
        
    print("\n--- Записи після видалення Джон ---")
    # Перевірка, що Джон видалено
    for record in book.data.values():
        print(record)

# -----------------------------------------------------------------
"""ВИКОНАННЯ"""
# -----------------------------------------------------------------

if __name__ == "__main__":
    run_example()
    
    
    