import re
from pathlib import Path


# После +7 или 8 идут трёхзначный код и семь цифр номера.
PHONE = re.compile(
    r"(?:\+7|8)[ -]?(?:\([0-9]{3}\)|[0-9]{3})[ -]?"
    r"[0-9]{3}[ -]?[0-9]{2}[ -]?[0-9]{2}"
)
IN_TEXT = re.compile(r"(?<![\w+])" + PHONE.pattern + r"(?!\w|[-+][0-9])")


def is_phone(text: str) -> bool:
    return PHONE.fullmatch(text.strip()) is not None


def find_phones(text: str) -> list[str]:
    return IN_TEXT.findall(text)


def main() -> None:
    while True:
        print("\n1 — проверить номер\n2 — найти номера в тексте"
              "\n3 — найти номера в файле\n0 — выход")
        choice = input("> ").strip()
        if choice == "0":
            return
        if choice == "1":
            print("Номер корректен" if is_phone(input("Номер: ")) else "Ошибочный формат")
            continue
        if choice == "2":
            text = input("Текст: ")
        elif choice == "3":
            path = Path(input("Путь к файлу: ").strip().strip('"'))
            try:
                text = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError, ValueError) as error:
                print(f"Не удалось прочитать файл: {error}")
                continue
        else:
            print("Выберите пункт от 0 до 3.")
            continue

        print("\n".join(find_phones(text)) or "Номера не найдены")


if __name__ == "__main__":
    main()
