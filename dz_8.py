from collections import UserDict
from datetime import datetime, date, timedelta
import pickle

class Field:
    '''
    Базовий клас для полів запису.
    '''
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    '''
    Клас для зберігання імені контакту. 
    '''
    pass

class Phone(Field):
    '''
    Клас для зберігання номера телефону. 
    Має валідацію формату (10 цифр).
    '''
    def __init__(self, value):
        self.validate(value)
        super().__init__(value)

    def validate(self, value):
        if not (value.isdigit() and len(value) == 10):
            raise ValueError("Phone number must contain exactly 10 digits")

class Birthday(Field):
    '''
    Клас для зберігання дати народження.
    Зберігається в полі value. 
    Тип - рядок формата DD.MM.YYYY.
    '''
    def __init__(self, value):
        self.validate(value)
        super().__init__(value)

    def validate(self, value):
        try:
            datetime.strptime(value, '%d.%m.%Y')
            # Додайте перевірку коректності даних
            # та перетворіть рядок на об'єкт datetime
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Record:
    '''
    Додавання телефонів.
    Видалення телефонів.
    Редагування телефонів.
    Пошук телефону.
    Додавання дати народження до контакту.

    '''
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None
        
    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                self.phones.remove(p)
                return
        return "Not number"
        
    def edit_phone(self, phone, new_phone):
        for i, p in enumerate(self.phones):
            if p.value == phone:
                self.phones[i] = Phone(new_phone)
                return
        raise ValueError

    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p
        return None
    
    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)
        

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}, birthday: {self.birthday}"

class AddressBook(UserDict):
    '''
    Додавання записів.
    Пошук записів за іменем.
    Видалення записів за іменем.

    '''
    
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self, days=7):
        '''
        Визначає контакти, у яких день народження припадає вперед на 7 днів включаючи поточний день. 
        Повертає список словників. Кожен словник містить два значення - ім’я з ключем "name", 
        та дата привітання з ключем "birthday”
        '''
        today = date.today()
        result = []

        for record in self.data.values():
            if not record.birthday:
                continue
            bdate = datetime.strptime(record.birthday.value, "%d.%m.%Y").date()
            try:
                birthday_this_year = bdate.replace(year=today.year)
            except ValueError:
                # 29 февраля в невисокосный год
                birthday_this_year = date(today.year, 2, 28)

            if birthday_this_year < today:
                try:
                    birthday_this_year = bdate.replace(year=today.year + 1)
                except ValueError:
                    birthday_this_year = date(today.year + 1, 2, 28)

            delta_days = (birthday_this_year - today).days
            if 0 <= delta_days <= days:
                # Переносим на понедельник, если день рождения на выходных
                congratulation_date = birthday_this_year
                if congratulation_date.weekday() == 5:  # суббота
                    congratulation_date += timedelta(days=2)
                elif congratulation_date.weekday() == 6:  # воскресенье
                    congratulation_date += timedelta(days=1)

                result.append({
                    "name": record.name.value,
                    "birthday": congratulation_date.strftime("%d.%m.%Y"),
                })

        return result


    def __str__(self):
        return "\n".join(str(record) for record in self.data.values())
    
def input_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except IndexError:
            return "Not enough arguments."
        except ValueError:
            return "Invalid input. Please check your command."
        except AttributeError:
            return "Contact not found or invalid operation"
    return wrapper


@input_error
def add_birthday(args, book):
    '''Додаємо до контакту день народження в форматі DD.MM.YYYY'''

    name, birthday = args[0], args[1]
    record = book.find(name)
    record.add_birthday(birthday)
    return f"Birthday added to contact {name}"

@input_error
def show_birthday(args, book):
    '''Показуємо день народження контакту'''
    name = args[0]
    record = book.find(name)
    if record.birthday == None:
        return f"Contact '{name}' dont have birthday"
    else:
        return record.birthday.value
    

@input_error
def birthdays(args, book):
    '''Повертає список користувачів, яких потрібно привітати по днях на наступному тижні'''

    return book.get_upcoming_birthdays()


@input_error
def add_contact(args, book: AddressBook):
    '''
    Додає новий контакт з іменем та телефонним номером, 
    або телефонний номер до контакту який вже існує.
    '''
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message

@input_error
def change_contact(args, book: AddressBook):
    '''
    Змінює телефонний номер для вказаного контакту.
    '''
    name, phone, new_phone, *_ = args
    record = book.find(name)
    record.edit_phone(phone, new_phone)
    return "Contact change"

@input_error
def show_phone(args, book: AddressBook):
    '''
    Показує телефонні номери для вказаного контакту.
    '''
    name, *_ = args
    record = book.find(name)

    if not record.phones:
        return (f"Contact {name} has no phone numbers")
    phones = ', '.join(p.value for p in record.phones)
    return phones
    

@input_error
def show_all(args, book: AddressBook):
    '''
    Показує всі контакти в адресній книзі.
    '''
    if not book.data:
        return "Address book is empty"
    else:
        return book
    

def save_data(book, filename="addressbook.pkl"):
    '''
    Серіалізація даних за допомогою pickle

    '''
    with open(filename, "wb") as f:
        print('book save')
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):
    '''
    Десеріалізація даних за допомогою pickle

    '''
    try:
        with open(filename, "rb") as f:
            print('book open')
            return pickle.load(f)

    except FileNotFoundError:
        return AddressBook()  
    # Повернення нової адресної книги, якщо файл не знайдено


if __name__ == '__main__':
    book = load_data()
    print("Welcome to the assistant bot!")
    while True:
        try:
            user_input = input("Enter a command: ")
            if not user_input:
                print("Please enter a command.")
                continue
            parts = user_input.split()
            command = parts[0].lower()
            args = parts[1:]

            if command in ["close", "exit"]:
                print("Good bye!")
                save_data(book)
                break

            elif command == "hello":
                print("How can I help you?")

            elif command == "add":
                print(add_contact(args, book))

            elif command == "change":
                print(change_contact(args, book))
        
            elif command == "phone":
                print(show_phone(args, book))

            elif command == "all":
                print(show_all(args, book))

            elif command == "add-birthday":
                print(add_birthday(args, book))

            elif command == "show-birthday":
                print(show_birthday(args, book))

            elif command == "birthdays":
                print(birthdays(args, book))

            else:
                print("Invalid command.")
        
        except KeyboardInterrupt:
            print("Good bye!")
            save_data(book)
            break
