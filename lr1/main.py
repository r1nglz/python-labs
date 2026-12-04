from datetime import date
from pathlib import Path
from xml.etree.ElementTree import ParseError

from booking import CATALOG, BookingBook, BookingError, Guest, Party, Reservation, Stay
from storage import load, save

DATA = Path(__file__).with_name("data.json")
ERRORS = (ValueError, KeyError, TypeError, OSError, ParseError)
MENU = ("1 — жильё | 2 — список броней | 3 — создать | 4 — изменить\n"
        "5 — удалить | 6 — экспорт | 7 — импорт | 0 — выход")


def catalog() -> None:
    for key, home in CATALOG.items():
        print(f"{key}. {home.title}, {home.address.city}, {home.address.street}; "
              f"до {home.capacity} чел., {home.rate.rubles} руб./ночь")


def details(number: int) -> Reservation:
    catalog()
    housing = int(input("Номер жилья: "))
    party = Party(Guest(input("Имя гостя: ").strip()), int(input("Сколько гостей: ")))
    stay = Stay(date.fromisoformat(input("Заезд (ГГГГ-ММ-ДД): ")),
                date.fromisoformat(input("Выезд (ГГГГ-ММ-ДД): ")))
    return Reservation(number, housing, party, stay)


def main() -> None:
    try:
        book = load(DATA) if DATA.exists() else BookingBook()
    except ERRORS as error:
        print(f"Не удалось открыть {DATA.name}: {error}. Исходный файл сохранён.")
        return
    print("Бронирование жилья")
    while True:
        try:
            print("\n" + MENU)
            action = input("> ").strip()
            if action == "0":
                return
            if action == "1":
                catalog()
                continue
            if action == "2":
                if not book.records:
                    print("Броней пока нет.")
                for r in book.records.values():
                    print(f"№{r.number} | {r.party.guest.name} | {CATALOG[r.housing].title}"
                          f" | {r.party.size} чел. | {r.stay.arrival} — {r.stay.departure}"
                          f" | {r.total} руб.")
                continue
            if action == "6":
                save(book, Path(input("Куда сохранить (.json/.xml): ")))
                print("Файл сохранён.")
                continue
            # Изменения вступают в силу после успешной записи на диск.
            edited = BookingBook()
            edited.records = book.records.copy()
            if action == "3":
                number = max(book.records, default=0) + 1
                edited.put(details(number))
            elif action == "4":
                number = int(input("Номер изменяемой брони: "))
                if number not in book.records:
                    raise BookingError("Бронь не найдена.")
                edited.put(details(number), update=True)
            elif action == "5":
                edited.remove(int(input("Номер удаляемой брони: ")))
            elif action == "7":
                edited = load(Path(input("Файл для импорта (.json/.xml): ")))
                if input("Заменить текущий список броней? (да/нет): ").lower() != "да":
                    continue
            else:
                print("Выберите пункт от 0 до 7.")
                continue
            save(edited, DATA)
            book = edited
            print("Изменения сохранены.")
        except ERRORS as error:
            print(f"Ошибка: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nВыход.")
            return


if __name__ == "__main__":
    main()
