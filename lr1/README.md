# ЛР 1. Бронирование жилья

Вариант 8. Из корня репозитория запустите в терминале:

```bash
cd lr1
python main.py
```

Требуется Python 3.9 или новее. Используется стандартная библиотека. В Windows также подходит команда `py main.py`.

Пункт 1 показывает каталог, 2 — список броней, 3–5 — создание, изменение и удаление. При создании выберите жильё, введите имя, количество гостей и даты в формате ГГГГ-ММ-ДД. Стоимость равна числу ночей, умноженному на тариф. Повторный заезд возможен в день предыдущего выезда.

После изменений список автоматически записывается в data.json рядом с программой. Для демонстрации выберите пункт 7 и введите `examples/bookings.json` или `examples/bookings.xml`. Подтвердите замену списка словом «да». Пункт 6 сохраняет копию в выбранном формате.

## Диаграмма классов

```mermaid
classDiagram
    Housing <|-- Apartment
    Housing <|-- House
    Housing <|-- Room
    Housing *-- Address
    Housing *-- Rate
    BookingBook "1" o-- "0..*" Reservation
    Reservation --> Housing : housing ID
    Reservation *-- Party
    Party *-- Guest
    Reservation *-- Stay
    BookingBook ..> BookingError : проверка брони
    ValueError <|-- BookingError
    class BookingBook {
        +put(item, update)
        +remove(number)
    }
    class Reservation {
        +int number
        +int housing
        +total
    }
    class Stay {
        +date arrival
        +date departure
        +overlaps(other)
        +nights
    }
```
