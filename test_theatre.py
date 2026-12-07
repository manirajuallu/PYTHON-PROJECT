import tempfile
import unittest
from pathlib import Path

from storage import JsonStore
from theatre import Theatre


class TheatreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = JsonStore(Path(self.temp_dir.name))
        self.theatre = Theatre(self.store)

    def tearDown(self):
        self.temp_dir.cleanup()

    def add_base_data(self):
        self.theatre.add_movie("M1", "Test Movie", "English", 120, "Drama")
        self.theatre.add_screen("S1", "Main Screen", 3)
        self.theatre.schedule_show("H1", "M1", "S1", "2026-12-10", "18:00", 250)

    def test_01_add_and_list_movie(self):
        self.theatre.add_movie("M1", "Test Movie", "English", 120, "Drama")
        self.assertEqual(len(self.theatre.movies), 1)
        self.assertEqual(self.theatre.movies[0].title, "Test Movie")

    def test_02_duplicate_movie_id_rejected(self):
        self.add_base_data()
        with self.assertRaises(ValueError):
            self.theatre.add_movie("M1", "Duplicate", "Hindi", 90, "Comedy")

    def test_03_positive_screen_capacity_required(self):
        with self.assertRaises(ValueError):
            self.theatre.add_screen("S1", "Screen", 0)

    def test_04_missing_movie_cannot_schedule_show(self):
        self.theatre.add_screen("S1", "Main Screen", 40)
        with self.assertRaises(ValueError):
            self.theatre.schedule_show("H1", "MISSING", "S1", "2026-12-10", "18:00", 200)

    def test_05_overlapping_show_rejected(self):
        self.add_base_data()
        with self.assertRaises(ValueError):
            self.theatre.schedule_show("H2", "M1", "S1", "2026-12-10", "19:00", 200)

    def test_06_show_starting_at_previous_end_is_allowed(self):
        self.add_base_data()
        self.theatre.schedule_show("H2", "M1", "S1", "2026-12-10", "20:00", 200)
        self.assertEqual(len(self.theatre.shows), 2)

    def test_07_book_multiple_seats_and_calculate_total(self):
        self.add_base_data()
        self.theatre.book_seats("B1", "Asha", "H1", ["1", "2"])
        booking = self.theatre.bookings[0]
        self.assertEqual(booking.total, 500)
        self.assertEqual(set(booking.seat_numbers), {"1", "2"})

    def test_08_already_booked_seat_rejected(self):
        self.add_base_data()
        self.theatre.book_seats("B1", "Asha", "H1", ["1"])
        with self.assertRaises(ValueError):
            self.theatre.book_seats("B2", "Ravi", "H1", ["1"])

    def test_09_duplicate_requested_seats_rejected(self):
        self.add_base_data()
        with self.assertRaises(ValueError):
            self.theatre.book_seats("B1", "Asha", "H1", ["1", "1"])

    def test_10_seat_outside_capacity_rejected(self):
        self.add_base_data()
        with self.assertRaises(ValueError):
            self.theatre.book_seats("B1", "Asha", "H1", ["4"])

    def test_11_cancel_releases_seats(self):
        self.add_base_data()
        self.theatre.book_seats("B1", "Asha", "H1", ["1", "2"])
        self.theatre.cancel_booking("B1")
        available, booked = self.theatre.get_seat_status("H1")
        self.assertEqual(set(available), {"1", "2", "3"})
        self.assertEqual(booked, [])

    def test_12_cancelled_booking_cannot_be_cancelled_again(self):
        self.add_base_data()
        self.theatre.book_seats("B1", "Asha", "H1", ["1"])
        self.theatre.cancel_booking("B1")
        with self.assertRaises(ValueError):
            self.theatre.cancel_booking("B1")

    def test_13_report_has_capacity_booked_available_and_revenue(self):
        self.add_base_data()
        self.theatre.book_seats("B1", "Asha", "H1", ["1", "2"])
        report = self.theatre.show_report("H1")
        self.assertEqual(report["capacity"], 3)
        self.assertEqual(report["booked"], 2)
        self.assertEqual(report["available"], 1)
        self.assertEqual(report["revenue"], 500)

    def test_14_missing_record_rejected(self):
        with self.assertRaises(ValueError):
            self.theatre.cancel_booking("MISSING")

    def test_15_data_persists_after_reload(self):
        self.add_base_data()
        self.theatre.book_seats("B1", "Asha", "H1", ["1"])
        reloaded = Theatre(self.store)
        self.assertEqual(len(reloaded.bookings), 1)
        self.assertEqual(reloaded.bookings[0].customer_name, "Asha")


if __name__ == "__main__":
    unittest.main()
