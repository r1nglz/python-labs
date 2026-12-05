import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from main import find_phones, is_phone, main


class PhoneTests(unittest.TestCase):
    def test_valid(self):
        for number in ("+79001234567", "89001234567", "+7 (900) 123-45-67",
                       "8-900-123-45-67", "8 (900) 123 45 67"):
            with self.subTest(number=number):
                self.assertTrue(is_phone(number))

    def test_invalid(self):
        for number in ("", "9001234567", "+89001234567", "8900123456",
                       "890012345678", "+7 (900 123-45-67", "8 900) 1234567",
                       "8 90О 1234567", "8 900\n1234567", "тел. 89001234567"):
            with self.subTest(number=number):
                self.assertFalse(is_phone(number))

    def test_search(self):
        text = "Звонить: +7 (900) 123-45-67, запасной (89007654321)."
        self.assertEqual(find_phones(text), ["+7 (900) 123-45-67", "89007654321"])

    def test_no_partial_matches(self):
        for text in ("189001234567", "890012345678", "+89001234567",
                     "код89001234567", "89001234567abc", "89001234567-89"):
            with self.subTest(text=text):
                self.assertEqual(find_phones(text), [])

    def test_menu(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "phones.txt"
            path.write_text("Контакт: 89001234567", encoding="utf-8-sig")
            answers = ["9", "1", "123", "2", "пусто", "3", str(path),
                       "3", str(path.with_suffix(".missing")), "0"]
            output = StringIO()
            with patch("builtins.input", side_effect=answers), redirect_stdout(output):
                main()
            for message in ("Выберите пункт", "Ошибочный формат", "Номера не найдены",
                            "89001234567", "Не удалось прочитать файл"):
                self.assertIn(message, output.getvalue())


if __name__ == "__main__":
    unittest.main()
