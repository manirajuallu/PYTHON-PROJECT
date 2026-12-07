from theatre import Theatre


def input_positive_int(prompt):
    while True:
        try:
            value = int(input(prompt).strip())
            if value <= 0:
                raise ValueError
            return value
        except ValueError:
            print("Error: enter a positive whole number.")


def input_positive_float(prompt):
    while True:
        try:
            value = float(input(prompt).strip())
            if value <= 0:
                raise ValueError
            return value
        except ValueError:
            print("Error: enter a positive number.")


class TheatreCLI:
    def __init__(self):
        self.theatre = Theatre()

    def list_movies(self):
        if not self.theatre.movies:
            print("No movies found.")
            return
        print("\nMovies")
        print("-" * 70)
        for movie in self.theatre.movies:
            print(
                f"{movie.movie_id} | {movie.title} | {movie.language} | "
                f"{movie.duration} min | {movie.genre}"
            )

    def list_screens(self):
        if not self.theatre.screens:
            print("No screens found.")
            return
        print("\nScreens")
        print("-" * 50)
        for screen in self.theatre.screens:
            print(f"{screen.screen_id} | {screen.screen_name} | {screen.seat_capacity} seats")

    def list_shows(self):
        if not self.theatre.shows:
            print("No shows found.")
            return
        print("\nShows")
        print("-" * 90)
        for show in self.theatre.shows:
            movie = self.theatre._find(self.theatre.movies, "movie_id", show.movie_id)
            screen = self.theatre._find(self.theatre.screens, "screen_id", show.screen_id)
            movie_name = movie.title if movie else "Unknown"
            screen_name = screen.screen_name if screen else "Unknown"
            print(
                f"{show.show_id} | {movie_name} | {screen_name} | "
                f"{show.date} {show.time} | Rs. {show.ticket_price:.2f}"
            )

    def list_bookings(self):
        if not self.theatre.bookings:
            print("No bookings found.")
            return
        print("\nBooking History")
        print("-" * 90)
        for booking in self.theatre.bookings:
            seats = ", ".join(booking.seat_numbers)
            print(
                f"{booking.booking_id} | {booking.customer_name} | "
                f"Show {booking.show_id} | Seats {seats} | "
                f"Rs. {booking.total:.2f} | {booking.status}"
            )

    def add_movie(self):
        try:
            result = self.theatre.add_movie(
                input("Movie ID: ").strip(),
                input("Title: ").strip(),
                input("Language: ").strip(),
                input_positive_int("Duration (minutes): "),
                input("Genre: ").strip(),
            )
            print(f"Success: {result}")
        except ValueError as error:
            print(f"Error: {error}")

    def add_screen(self):
        try:
            result = self.theatre.add_screen(
                input("Screen ID: ").strip(),
                input("Screen name: ").strip(),
                input_positive_int("Seat capacity: "),
            )
            print(f"Success: {result}")
        except ValueError as error:
            print(f"Error: {error}")

    def schedule_show(self):
        try:
            result = self.theatre.schedule_show(
                input("Show ID: ").strip(),
                input("Movie ID: ").strip(),
                input("Screen ID: ").strip(),
                input("Date (YYYY-MM-DD): ").strip(),
                input("Time (HH:MM): ").strip(),
                input_positive_float("Ticket price: "),
            )
            print(f"Success: {result}")
        except ValueError as error:
            print(f"Error: {error}")

    def view_seats(self):
        show_id = input("Show ID: ").strip()
        try:
            available, booked = self.theatre.get_seat_status(show_id)
            print("Available: " + (", ".join(available) if available else "None"))
            print("Booked: " + (", ".join(booked) if booked else "None"))
        except ValueError as error:
            print(f"Error: {error}")

    def book_seats(self):
        try:
            show_id = input("Show ID: ").strip()
            seat_text = input("Seat numbers (comma-separated): ").strip()
            seats = [seat.strip() for seat in seat_text.split(",") if seat.strip()]
            booking_id = input("Booking ID: ").strip()
            result = self.theatre.book_seats(
                booking_id,
                input("Customer name: ").strip(),
                show_id,
                seats,
            )
            print(f"Success: {result}")
            booking = self.theatre._find(
                self.theatre.bookings,
                "booking_id",
                booking_id,
            )
            if booking:
                print(
                    f"Confirmation: {booking.booking_id} | "
                    f"{booking.customer_name} | Seats {', '.join(booking.seat_numbers)} | "
                    f"Total Rs. {booking.total:.2f}"
                )
        except ValueError as error:
            print(f"Error: {error}")

    def cancel_booking(self):
        try:
            print(self.theatre.cancel_booking(input("Booking ID: ").strip()))
        except ValueError as error:
            print(f"Error: {error}")

    def show_report(self):
        show_id = input("Show ID: ").strip()
        try:
            report = self.theatre.show_report(show_id)
            print("\nShow Occupancy Report")
            print("-" * 50)
            print(f"Show: {report['show'].show_id}")
            print(f"Movie: {report['movie'].title}")
            print(f"Screen: {report['screen'].screen_name}")
            print(f"Capacity: {report['capacity']}")
            print(f"Booked seats: {report['booked']}")
            print(f"Available seats: {report['available']}")
            print(f"Revenue: Rs. {report['revenue']:.2f}")
        except ValueError as error:
            print(f"Error: {error}")

    def menu(self):
        options = {
            "1": ("Add movie", self.add_movie),
            "2": ("List movies", self.list_movies),
            "3": ("Add screen", self.add_screen),
            "4": ("List screens", self.list_screens),
            "5": ("Schedule show", self.schedule_show),
            "6": ("List shows", self.list_shows),
            "7": ("View available/booked seats", self.view_seats),
            "8": ("Book seats", self.book_seats),
            "9": ("Cancel booking", self.cancel_booking),
            "10": ("Display booking history", self.list_bookings),
            "11": ("Show occupancy and revenue report", self.show_report),
        }
        print("Welcome to the Movie Theatre Seat Booking and Ticketing System")
        while True:
            print("\nMain Menu")
            for key, (label, _) in options.items():
                print(f"{key}. {label}")
            print("0. Exit")
            choice = input("Choose an option: ").strip()
            if choice == "0":
                print("Thank you. Goodbye!")
                break
            if choice in options:
                options[choice][1]()
            else:
                print("Error: invalid menu option.")
