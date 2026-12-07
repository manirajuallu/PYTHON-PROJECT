import json
from pathlib import Path

from models import Booking, Movie, Screen, Show


DATA_DIR = Path(__file__).resolve().parent / "data"


class JsonStore:
    def __init__(self, data_dir=DATA_DIR):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.movies_file = self.data_dir / "movies.json"
        self.screens_file = self.data_dir / "screens.json"
        self.shows_file = self.data_dir / "shows.json"
        self.bookings_file = self.data_dir / "bookings.json"

    def _load(self, path, default):
        if not path.exists():
            return default()
        try:
            with path.open("r", encoding="utf-8") as handle:
                return json.load(handle)
        except (json.JSONDecodeError, OSError) as error:
            raise RuntimeError(f"Could not read {path.name}: {error}") from error

    def _save(self, path, records):
        try:
            with path.open("w", encoding="utf-8") as handle:
                json.dump(records, handle, indent=4)
        except OSError as error:
            raise RuntimeError(f"Could not write {path.name}: {error}") from error

    def load_all(self):
        movie_dicts = self._load(self.movies_file, list)
        screen_dicts = self._load(self.screens_file, list)
        show_dicts = self._load(self.shows_file, list)
        booking_dicts = self._load(self.bookings_file, list)

        return (
            [Movie(**item) for item in movie_dicts],
            [Screen(**item) for item in screen_dicts],
            [Show(**item) for item in show_dicts],
            [Booking(**item) for item in booking_dicts],
        )

    def save_all(self, movies, screens, shows, bookings):
        self._save(self.movies_file, [item.to_dict() for item in movies])
        self._save(self.screens_file, [item.to_dict() for item in screens])
        self._save(self.shows_file, [item.to_dict() for item in shows])
        self._save(self.bookings_file, [item.to_dict() for item in bookings])
