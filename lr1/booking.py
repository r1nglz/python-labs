"""Предметная модель системы бронирования."""
from dataclasses import dataclass
from datetime import date


class BookingError(ValueError):
    """Нарушение правил бронирования."""


@dataclass(frozen=True)
class Guest:
    name: str

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise BookingError("Введите имя гостя.")


@dataclass(frozen=True)
class Address:
    city: str
    street: str


@dataclass(frozen=True)
class Rate:
    rubles: int

    def cost(self, nights: int) -> int:
        return self.rubles * nights


@dataclass(frozen=True)
class Housing:
    title: str
    address: Address
    capacity: int
    rate: Rate


class Apartment(Housing):
    """Квартира целиком."""


class House(Housing):
    """Отдельный дом."""


class Room(Housing):
    """Комната."""


CATALOG = {
    1: Apartment("Квартира у парка", Address("Москва", "Парковая, 6"), 3, Rate(3500)),
    2: House("Дом у озера", Address("Тверь", "Озёрная, 2"), 6, Rate(6500)),
    3: Room("Комната в центре", Address("Тула", "Садовая, 10"), 2, Rate(1800)),
}


@dataclass(frozen=True)
class Stay:
    arrival: date
    departure: date

    def __post_init__(self) -> None:
        if self.arrival >= self.departure:
            raise BookingError("Выезд должен быть позже заезда.")

    def overlaps(self, other: "Stay") -> bool:
        # В день выезда жильё доступно для следующего гостя.
        return self.arrival < other.departure and other.arrival < self.departure

    @property
    def nights(self) -> int:
        return (self.departure - self.arrival).days


@dataclass(frozen=True)
class Party:
    guest: Guest
    size: int


@dataclass(frozen=True)
class Reservation:
    number: int
    housing: int
    party: Party
    stay: Stay

    @property
    def total(self) -> int:
        return CATALOG[self.housing].rate.cost(self.stay.nights)


class BookingBook:
    def __init__(self) -> None:
        self.records: dict[int, Reservation] = {}

    def put(self, item: Reservation, *, update: bool = False) -> None:
        if (item.number in self.records) != update:
            raise BookingError("Номер брони занят или запись для изменения отсутствует.")
        if item.number < 1 or item.housing not in CATALOG:
            raise BookingError("Неверный номер брони или жилья.")
        if not 1 <= item.party.size <= CATALOG[item.housing].capacity:
            raise BookingError("Число гостей вне допустимого диапазона.")
        for other in self.records.values():
            if (other.number != item.number and other.housing == item.housing
                    and other.stay.overlaps(item.stay)):
                raise BookingError("На эти даты жильё уже забронировано.")
        self.records[item.number] = item

    def remove(self, number: int) -> None:
        if number not in self.records:
            raise BookingError("Бронь не найдена.")
        del self.records[number]
