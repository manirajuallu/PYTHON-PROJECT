from datetime import datetime

from models import Booking, Movie, Screen, Show
from storage import JsonStore


class Theatre:
    def __init__(self, store=None):
        self.store = store or JsonStore()
        (
            self.movies,
            self.screens,
            self.shows,
            self.bookings,
        ) = self.store.load_all()

    def save(self):
        self.store.save_all(
            self.movies,
            self.screens,
            self.shows,
            self.bookings,
        )

    def _find(self, collection, field_name, value):
        for item in collection:
            if getattr(item, field_name) == value:
                return item
        return None

    def add_movie(self, movie_id, title, language, duration, genre):
        if not all([movie_id, title, language, genre]):
            raise ValueError("Movie ID, title, language and genre are required.")
        if self._find(self.movies, "movie_id", movie_id):
            raise ValueError("Movie ID already exists.")
        if not isinstance(duration, int) or duration <= 0:
            raise ValueError("Duration must be a positive whole number.")
        self.movies.append(Movie(movie_id, title, language, duration, genre))
        self.save()
        return "Movie added successfully."

    def add_screen(self, screen_id, screen_name, seat_capacity):
        if not screen_id or not screen_name:
            raise ValueError("Screen ID and name are required.")
        if self._find(self.screens, "screen_id", screen_id):
            raise ValueError("Screen ID already exists.")
        if not isinstance(seat_capacity, int) or seat_capacity <= 0:
            raise ValueError("Seat capacity must be a positive whole number.")
        self.screens.append(Screen(screen_id, screen_name, seat_capacity))
        self.save()
        return "Screen added successfully."

    def schedule_show(self, show_id, movie_id, screen_id, show_date, show_time, ticket_price):
        if self._find(self.shows, "show_id", show_id):
            raise ValueError("Show ID already exists.")
        if not self._find(self.movies, "movie_id", movie_id):
            raise ValueError("Movie ID was not found.")
        screen = self._find(self.screens, "screen_id", screen_id)
        if not screen:
            raise ValueError("Screen ID was not found.")

        try:
            start = datetime.strptime(f"{show_date} {show_time}", "%Y-%m-%d %H:%M")
        except ValueError as error:
            raise ValueError("Date/time format must be YYYY-MM-DD and HH:MM.") from error
        if ticket_price <= 0:
            raise ValueError("Ticket price must be greater than zero.")

        for existing in self.shows:
            if existing.screen_id != screen_id or existing.date != show_date:
                continue
            existing_start = datetime.strptime(
                f"{existing.date} {existing.time}",
                "%Y-%m-%d %H:%M",
            )
            existing_movie = self._find(self.movies, "movie_id", existing.movie_id)
            existing_end = existing_start
            if existing_movie:
                existing_end = datetime.fromtimestamp(
                    existing_start.timestamp() + existing_movie.duration * 60
                )
            movie = self._find(self.movies, "movie_id", movie_id)
            new_end = datetime.fromtimestamp(start.timestamp() + movie.duration * 60)
            if start < existing_end and new_end > existing_start:
                raise ValueError("The screen already has an overlapping show.")

        self.shows.append(
            Show(show_id, movie_id, screen_id, show_date, show_time, ticket_price)
        )
        self.save()
        return "Show scheduled successfully."

    def _active_seats(self, show_id):
        seats = set()
        for booking in self.bookings:
            if booking.show_id == show_id and booking.status == "ACTIVE":
                seats.update(booking.seat_numbers)
        return seats

    def get_seat_status(self, show_id):
        show = self._find(self.shows, "show_id", show_id)
        if not show:
            raise ValueError("Show ID was not found.")
        screen = self._find(self.screens, "screen_id", show.screen_id)
        if not screen:
            raise ValueError("Screen for this show was not found.")
        booked = self._active_seats(show_id)
        available = [seat for seat in screen.seat_numbers() if seat not in booked]
        return available, sorted(booked, key=int)

    def book_seats(self, booking_id, customer_name, show_id, seat_numbers):
        if not booking_id or not customer_name:
            raise ValueError("Booking ID and customer name are required.")
        if self._find(self.bookings, "booking_id", booking_id):
            raise ValueError("Booking ID already exists.")
        show = self._find(self.shows, "show_id", show_id)
        if not show:
            raise ValueError("Show ID was not found.")
        if not seat_numbers:
            raise ValueError("At least one seat must be selected.")

        cleaned = []
        for seat in seat_numbers:
            seat = str(seat).strip()
            if seat not in cleaned:
                cleaned.append(seat)
        if len(cleaned) != len(seat_numbers):
            raise ValueError("Duplicate seats are not allowed.")

        screen = self._find(self.screens, "screen_id", show.screen_id)
        valid_seats = set(screen.seat_numbers())
        if any(seat not in valid_seats for seat in cleaned):
            raise ValueError("One or more seats are outside the screen capacity.")

        available, _ = self.get_seat_status(show_id)
        unavailable = [seat for seat in cleaned if seat not in available]
        if unavailable:
            raise ValueError(
                f"Seats already booked: {', '.join(unavailable)}"
            )

        total = round(show.ticket_price * len(cleaned), 2)
        self.bookings.append(
            Booking(booking_id, customer_name, show_id, cleaned, total, "ACTIVE")
        )
        self.save()
        return "Booking created successfully."

    def cancel_booking(self, booking_id):
        booking = self._find(self.bookings, "booking_id", booking_id)
        if not booking:
            raise ValueError("Booking ID was not found.")
        if booking.status != "ACTIVE":
            raise ValueError("Only active bookings can be cancelled.")
        booking.status = "CANCELLED"
        self.save()
        return "Booking cancelled successfully."

    def show_report(self, show_id):
        show = self._find(self.shows, "show_id", show_id)
        if not show:
            raise ValueError("Show ID was not found.")
        screen = self._find(self.screens, "screen_id", show.screen_id)
        movie = self._find(self.movies, "movie_id", show.movie_id)
        active_bookings = [
            booking
            for booking in self.bookings
            if booking.show_id == show_id and booking.status == "ACTIVE"
        ]
        booked_count = sum(len(booking.seat_numbers) for booking in active_bookings)
        revenue = sum(booking.total for booking in active_bookings)
        return {
            "show": show,
            "screen": screen,
            "movie": movie,
            "capacity": screen.seat_capacity,
            "booked": booked_count,
            "available": screen.seat_capacity - booked_count,
            "revenue": round(revenue, 2),
        }
