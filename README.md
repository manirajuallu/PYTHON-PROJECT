# Movie Theatre Seat Booking and Ticketing System

A Python project for managing movies, screens, shows, seat bookings,
cancellations and reports. It includes a Streamlit web interface and a
command-line interface.

## Requirements

- Python 3.9 or newer
- Streamlit

## Run the Streamlit app

```powershell
cd C:\Pyhton_Project_Codex
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Streamlit prints a local URL (usually `http://localhost:8501`) when the app
starts. The command-line interface remains available with:

```powershell
python main.py
```

## Data files

The application stores records in JSON files in the `data` directory:

- `data/movies.json`
- `data/screens.json`
- `data/shows.json`
- `data/bookings.json`

The supplied sample data includes two movies, two screens and two shows.

## Main operations

Use the sidebar to navigate between the dashboard, movie/screen management,
show scheduling, seat booking, booking history and reports.
All successful changes are saved immediately, so records remain available
after restarting the program.

## Tests

Run the automated test cases with:

```powershell
python -m unittest -v test_theatre.py
```
