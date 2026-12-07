from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass
class Movie:
    movie_id: str
    title: str
    language: str
    duration: int
    genre: str

    def to_dict(self):
        return {
            "movie_id": self.movie_id,
            "title": self.title,
            "language": self.language,
            "duration": self.duration,
            "genre": self.genre,
        }


@dataclass
class Screen:
    screen_id: str
    screen_name: str
    seat_capacity: int

    def seat_numbers(self):
        return [str(number) for number in range(1, self.seat_capacity + 1)]

    def to_dict(self):
        return {
            "screen_id": self.screen_id,
            "screen_name": self.screen_name,
            "seat_capacity": self.seat_capacity,
        }


@dataclass
class Show:
    show_id: str
    movie_id: str
    screen_id: str
    date: str
    time: str
    ticket_price: float

    def to_dict(self):
        return {
            "show_id": self.show_id,
            "movie_id": self.movie_id,
            "screen_id": self.screen_id,
            "date": self.date,
            "time": self.time,
            "ticket_price": self.ticket_price,
        }


@dataclass
class Booking:
    booking_id: str
    customer_name: str
    show_id: str
    seat_numbers: list[str] = field(default_factory=list)
    total: float = 0.0
    status: str = "ACTIVE"

    def to_dict(self):
        return {
            "booking_id": self.booking_id,
            "customer_name": self.customer_name,
            "show_id": self.show_id,
            "seat_numbers": self.seat_numbers,
            "total": self.total,
            "status": self.status,
        }
