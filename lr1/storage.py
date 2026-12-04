"""Два представления одного списка броней."""
import json
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
from xml.etree import ElementTree as ET

from booking import BookingBook, BookingError, Guest, Party, Reservation, Stay


def row(item: Reservation) -> dict:
    return dict(number=item.number, housing=item.housing, guest=item.party.guest.name,
                people=item.party.size, arrival=item.stay.arrival.isoformat(),
                departure=item.stay.departure.isoformat())


def integer(value: object) -> int:
    if type(value) is int or (isinstance(value, str) and value.isdecimal()):
        return int(value)
    raise BookingError("Ожидалось целое число.")


def load(path: Path) -> BookingBook:
    book = BookingBook()
    if path.suffix.lower() == ".json":
        rows = json.loads(path.read_text(encoding="utf-8"))["reservations"]
        if not isinstance(rows, list):
            raise BookingError("Ожидался список reservations.")
    elif path.suffix.lower() == ".xml":
        root = ET.parse(path).getroot()
        if root.tag != "reservations" or any(n.tag != "reservation" for n in root):
            raise BookingError("Неверная структура XML.")
        rows = [node.attrib for node in root]
    else:
        raise BookingError("Укажите файл .xml или .json.")
    for r in rows:
        party = Party(Guest(r["guest"]), integer(r["people"]))
        stay = Stay(date.fromisoformat(r["arrival"]), date.fromisoformat(r["departure"]))
        book.put(Reservation(integer(r["number"]), integer(r["housing"]), party, stay))
    return book


def save(book: BookingBook, path: Path) -> None:
    rows = [row(item) for item in book.records.values()]
    if path.suffix.lower() == ".json":
        data = json.dumps({"reservations": rows}, ensure_ascii=False, indent=2)
    elif path.suffix.lower() == ".xml":
        root = ET.Element("reservations")
        for r in rows:
            ET.SubElement(root, "reservation", {k: str(v) for k, v in r.items()})
        ET.indent(root)
        data = ET.tostring(root, encoding="unicode")
    else:
        raise BookingError("Укажите файл .xml или .json.")
    # Замена после полной записи сохраняет старый файл при сбое.
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
    try:
        temp.write_text(data + "\n", encoding="utf-8")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
