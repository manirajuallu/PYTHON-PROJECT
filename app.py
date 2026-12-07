from datetime import date, time

import streamlit as st

from theatre import Theatre


st.set_page_config(
    page_title="Silver Screen | Theatre Manager",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root {
        --ink: #e9edf7;
        --muted: #9ba8bf;
        --panel: #151d2b;
        --panel-light: #1b2637;
        --accent: #ff5b5f;
        --accent-light: #ff8588;
        --line: rgba(165, 181, 207, .13);
    }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #0c111b; color: var(--ink); }
    [data-testid="stHeader"] { background: rgba(12, 17, 27, .88); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #121a28 0%, #0e1520 100%);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--muted); }
    h1, h2, h3 { font-family: 'Manrope', sans-serif !important; letter-spacing: -.035em; }
    h1 { font-weight: 800 !important; }
    .eyebrow {
        color: var(--accent-light); font-size: .73rem; font-weight: 700;
        letter-spacing: .15em; text-transform: uppercase; margin-bottom: .35rem;
    }
    .page-title { font-family: 'Manrope', sans-serif; font-size: 2.45rem; font-weight: 800; letter-spacing: -.05em; }
    .page-subtitle { color: var(--muted); margin-top: -.25rem; margin-bottom: 1.7rem; }
    .metric-card {
        background: linear-gradient(145deg, #192436, #121a27);
        border: 1px solid var(--line); border-radius: 16px;
        padding: 1rem 1.15rem; min-height: 112px;
    }
    .metric-label { color: var(--muted); font-size: .82rem; }
    .metric-value { font-family: 'Manrope', sans-serif; font-size: 1.8rem; font-weight: 800; margin-top: .35rem; }
    .metric-caption { color: #78869d; font-size: .76rem; margin-top: .1rem; }
    .show-card {
        background: var(--panel); border: 1px solid var(--line);
        border-radius: 14px; padding: 1rem 1.1rem; margin: .45rem 0;
    }
    .show-title { color: var(--ink); font-weight: 700; font-size: 1rem; }
    .show-detail { color: var(--muted); font-size: .82rem; margin-top: .25rem; }
    .seat-legend { color: var(--muted); font-size: .82rem; }
    div[data-testid="stForm"] {
        background: var(--panel); border: 1px solid var(--line);
        padding: 1.1rem 1.2rem; border-radius: 16px;
    }
    .stButton > button[kind="primary"], .stFormSubmitButton > button {
        background: var(--accent); border: 0; color: white; font-weight: 700;
        border-radius: 10px; min-height: 2.7rem;
    }
    .stButton > button[kind="primary"]:hover, .stFormSubmitButton > button:hover {
        background: #e94b50; border: 0; color: white;
    }
    [data-testid="stMetric"] {
        background: var(--panel); border: 1px solid var(--line);
        padding: .8rem 1rem; border-radius: 13px;
    }
    [data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 12px; }
    hr { border-color: var(--line); }
    </style>
    """,
    unsafe_allow_html=True,
)

try:
    theatre = Theatre()
except (RuntimeError, OSError, TypeError, ValueError) as error:
    st.error(f"Could not load theatre data: {error}")
    st.stop()


def title(eyebrow, heading, subtitle):
    st.markdown(
        f'<div class="eyebrow">{eyebrow}</div>'
        f'<div class="page-title">{heading}</div>'
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def show_label(show):
    movie = theatre._find(theatre.movies, "movie_id", show.movie_id)
    screen = theatre._find(theatre.screens, "screen_id", show.screen_id)
    movie_title = movie.title if movie else show.movie_id
    screen_name = screen.screen_name if screen else show.screen_id
    return f"{movie_title} · {show.date} {show.time} · {screen_name} ({show.show_id})"


def show_rows():
    rows = []
    for show in sorted(theatre.shows, key=lambda item: (item.date, item.time)):
        movie = theatre._find(theatre.movies, "movie_id", show.movie_id)
        screen = theatre._find(theatre.screens, "screen_id", show.screen_id)
        rows.append(
            {
                "Show ID": show.show_id,
                "Movie": movie.title if movie else show.movie_id,
                "Screen": screen.screen_name if screen else show.screen_id,
                "Date": show.date,
                "Time": show.time,
                "Ticket price": f"Rs. {show.ticket_price:,.2f}",
            }
        )
    return rows


def booking_rows(bookings):
    rows = []
    for booking in bookings:
        show = theatre._find(theatre.shows, "show_id", booking.show_id)
        movie = (
            theatre._find(theatre.movies, "movie_id", show.movie_id)
            if show
            else None
        )
        rows.append(
            {
                "Booking ID": booking.booking_id,
                "Customer": booking.customer_name,
                "Movie": movie.title if movie else booking.show_id,
                "Show ID": booking.show_id,
                "Seats": ", ".join(booking.seat_numbers),
                "Total": f"Rs. {booking.total:,.2f}",
                "Status": booking.status.title(),
            }
        )
    return rows


def save_operation(operation):
    try:
        message = operation()
        st.success(message)
        st.rerun()
    except (ValueError, RuntimeError, OSError) as error:
        st.error(str(error))


with st.sidebar:
    st.markdown(
        '<div style="font-size:2rem">🎬</div>'
        '<div style="font-family:Manrope,sans-serif;font-size:1.15rem;'
        'font-weight:800;color:#e9edf7">SILVER SCREEN</div>'
        '<div style="font-size:.76rem;color:#9ba8bf;margin:.15rem 0 1.25rem">'
        "THEATRE MANAGEMENT</div>",
        unsafe_allow_html=True,
    )
    page = st.radio(
        "Workspace",
        [
            "Overview",
            "Movies & screens",
            "Shows",
            "Book tickets",
            "Bookings",
            "Reports",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Local JSON storage · Changes save automatically")


if page == "Overview":
    title("THEATRE DASHBOARD", "Good evening.", "Your theatre at a glance.")
    total_active = sum(booking.status == "ACTIVE" for booking in theatre.bookings)
    total_revenue = round(
        sum(
            booking.total
            for booking in theatre.bookings
            if booking.status == "ACTIVE"
        ),
        2,
    )
    columns = st.columns(4)
    metrics = [
        ("Now showing", len(theatre.shows), "Scheduled showtimes"),
        ("Movies", len(theatre.movies), "In your catalogue"),
        ("Active bookings", total_active, "Confirmed reservations"),
        ("Booking revenue", f"Rs. {total_revenue:,.0f}", "Active bookings"),
    ]
    for column, (label, value, caption) in zip(columns, metrics):
        column.markdown(
            f'<div class="metric-card"><div class="metric-label">{label}</div>'
            f'<div class="metric-value">{value}</div>'
            f'<div class="metric-caption">{caption}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("### Upcoming shows")
    if theatre.shows:
        for show in sorted(theatre.shows, key=lambda item: (item.date, item.time)):
            movie = theatre._find(theatre.movies, "movie_id", show.movie_id)
            screen = theatre._find(theatre.screens, "screen_id", show.screen_id)
            movie_title = movie.title if movie else show.movie_id
            screen_title = screen.screen_name if screen else show.screen_id
            st.markdown(
                f'<div class="show-card"><div class="show-title">{movie_title}</div>'
                f'<div class="show-detail">{show.date} at {show.time} &nbsp;·&nbsp; '
                f'{screen_title} &nbsp;·&nbsp; Rs. {show.ticket_price:,.2f}</div></div>',
                unsafe_allow_html=True,
            )
    else:
        st.info("No shows scheduled yet. Add movies and schedule your first show.")

elif page == "Movies & screens":
    title("CATALOGUE", "Movies & screens", "Manage the films and auditoriums at your theatre.")
    movie_tab, screen_tab = st.tabs(["Movies", "Screens"])
    with movie_tab:
        with st.form("add_movie_form", clear_on_submit=True):
            st.subheader("Add a movie")
            one, two = st.columns(2)
            movie_id = one.text_input("Movie ID", placeholder="e.g. M003")
            movie_title = two.text_input("Movie title", placeholder="Film title")
            language = one.text_input("Language", placeholder="English")
            duration = two.number_input("Duration (minutes)", min_value=1, value=120, step=5)
            genre = st.text_input("Genre", placeholder="Drama")
            submitted = st.form_submit_button("Add movie", type="primary")
            if submitted:
                save_operation(
                    lambda: theatre.add_movie(
                        movie_id.strip(),
                        movie_title.strip(),
                        language.strip(),
                        int(duration),
                        genre.strip(),
                    )
                )
        st.markdown("### Movie catalogue")
        if theatre.movies:
            st.dataframe(
                [
                    {
                        "Movie ID": movie.movie_id,
                        "Title": movie.title,
                        "Language": movie.language,
                        "Duration": f"{movie.duration} min",
                        "Genre": movie.genre,
                    }
                    for movie in theatre.movies
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No movies added yet.")

    with screen_tab:
        with st.form("add_screen_form", clear_on_submit=True):
            st.subheader("Add a screen")
            one, two = st.columns(2)
            screen_id = one.text_input("Screen ID", placeholder="e.g. S003")
            screen_name = two.text_input("Screen name", placeholder="Screen Three")
            capacity = st.number_input("Seat capacity", min_value=1, value=40, step=1)
            submitted = st.form_submit_button("Add screen", type="primary")
            if submitted:
                save_operation(
                    lambda: theatre.add_screen(
                        screen_id.strip(), screen_name.strip(), int(capacity)
                    )
                )
        st.markdown("### Your screens")
        if theatre.screens:
            st.dataframe(
                [
                    {
                        "Screen ID": screen.screen_id,
                        "Name": screen.screen_name,
                        "Seat capacity": screen.seat_capacity,
                    }
                    for screen in theatre.screens
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No screens added yet.")

elif page == "Shows":
    title("SCHEDULE", "Showtimes", "Plan screenings. Overlapping shows on a screen are rejected.")
    if not theatre.movies or not theatre.screens:
        st.info("Add at least one movie and one screen before scheduling a show.")
    else:
        with st.form("schedule_show_form", clear_on_submit=True):
            st.subheader("Schedule a show")
            one, two = st.columns(2)
            show_id = one.text_input("Show ID", placeholder="e.g. H003")
            movie_choice = two.selectbox(
                "Movie", theatre.movies, format_func=lambda movie: f"{movie.title} ({movie.movie_id})"
            )
            screen_choice = one.selectbox(
                "Screen",
                theatre.screens,
                format_func=lambda screen: f"{screen.screen_name} · {screen.seat_capacity} seats",
            )
            show_date = two.date_input("Date", value=date.today())
            show_time = one.time_input("Start time", value=time(18, 0), step=300)
            ticket_price = two.number_input(
                "Ticket price (Rs.)", min_value=0.01, value=250.0, step=10.0
            )
            submitted = st.form_submit_button("Schedule show", type="primary")
            if submitted:
                save_operation(
                    lambda: theatre.schedule_show(
                        show_id.strip(),
                        movie_choice.movie_id,
                        screen_choice.screen_id,
                        show_date.isoformat(),
                        show_time.strftime("%H:%M"),
                        float(ticket_price),
                    )
                )
    st.markdown("### Scheduled shows")
    if theatre.shows:
        st.dataframe(show_rows(), use_container_width=True, hide_index=True)
    else:
        st.info("No shows scheduled yet.")

elif page == "Book tickets":
    title("RESERVATIONS", "Book your seats", "Choose a show, pick available seats and confirm.")
    if not theatre.shows:
        st.info("There are no shows to book yet.")
    else:
        selected_show = st.selectbox("Select a show", theatre.shows, format_func=show_label)
        available, booked = theatre.get_seat_status(selected_show.show_id)
        screen = theatre._find(theatre.screens, "screen_id", selected_show.screen_id)
        movie = theatre._find(theatre.movies, "movie_id", selected_show.movie_id)
        info, seat_box = st.columns([1, 1.5])
        with info:
            st.markdown(f"### {movie.title if movie else selected_show.movie_id}")
            st.caption(
                f"{selected_show.date} · {selected_show.time} · "
                f"{screen.screen_name if screen else selected_show.screen_id}"
            )
            st.metric("Price per ticket", f"Rs. {selected_show.ticket_price:,.2f}")
            st.markdown(
                f'<span class="seat-legend">🟢 Available: {len(available)}'
                f' &nbsp;&nbsp; 🔴 Booked: {len(booked)}</span>',
                unsafe_allow_html=True,
            )
        with seat_box:
            st.markdown("#### Seat availability")
            st.caption("Seat numbers are assigned sequentially for each screen.")
            if screen and screen.seat_capacity <= 80:
                seat_numbers = screen.seat_numbers()
                for start in range(0, len(seat_numbers), 10):
                    row_seats = seat_numbers[start : start + 10]
                    seat_cols = st.columns(len(row_seats))
                    for column, seat_number in zip(seat_cols, row_seats):
                        booked_seat = seat_number in booked
                        column.markdown(
                            f"{'🔴' if booked_seat else '🟢'} **{seat_number}**"
                        )
            if available:
                selected_seats = st.multiselect(
                    "Select available seats",
                    available,
                    format_func=lambda seat: f"Seat {seat}",
                )
                customer_name = st.text_input("Customer name")
                booking_number = len(theatre.bookings) + 1
                booking_id = f"BK-{booking_number:04d}"
                while theatre._find(
                    theatre.bookings, "booking_id", booking_id
                ):
                    booking_number += 1
                    booking_id = f"BK-{booking_number:04d}"
                st.caption(f"Booking reference: **{booking_id}**")
                total = len(selected_seats) * selected_show.ticket_price
                st.markdown(f"### Total: Rs. {total:,.2f}")
                if st.button(
                    "Confirm booking", type="primary", disabled=not selected_seats
                ):
                    save_operation(
                        lambda: theatre.book_seats(
                            booking_id,
                            customer_name.strip(),
                            selected_show.show_id,
                            selected_seats,
                        )
                    )
            else:
                st.warning("This show is fully booked.")

elif page == "Bookings":
    title("RESERVATION DESK", "Booking history", "Review reservations and cancel active bookings.")
    status_filter = st.selectbox("Show bookings", ["All", "Active", "Cancelled"])
    filtered = theatre.bookings
    if status_filter == "Active":
        filtered = [booking for booking in filtered if booking.status == "ACTIVE"]
    elif status_filter == "Cancelled":
        filtered = [booking for booking in filtered if booking.status == "CANCELLED"]
    if filtered:
        st.dataframe(
            booking_rows(filtered),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No bookings match this filter.")
    active_bookings = [
        booking for booking in theatre.bookings if booking.status == "ACTIVE"
    ]
    if active_bookings:
        st.markdown("### Cancel a booking")
        selected_booking = st.selectbox(
            "Active booking",
            active_bookings,
            format_func=lambda booking: (
                f"{booking.booking_id} · {booking.customer_name} · "
                f"{booking.show_id} · seats {', '.join(booking.seat_numbers)}"
            ),
        )
        if st.button("Cancel selected booking", type="primary"):
            save_operation(lambda: theatre.cancel_booking(selected_booking.booking_id))

elif page == "Reports":
    title("INSIGHTS", "Show reports", "Track occupancy and active-booking revenue by screening.")
    if not theatre.shows:
        st.info("Schedule a show to see its report.")
    else:
        selected_show = st.selectbox(
            "Select a show", theatre.shows, format_func=show_label, key="report_show"
        )
        report = theatre.show_report(selected_show.show_id)
        movie_name = report["movie"].title if report["movie"] else selected_show.movie_id
        screen_name = (
            report["screen"].screen_name if report["screen"] else selected_show.screen_id
        )
        st.markdown(f"### {movie_name}")
        st.caption(
            f"{selected_show.date} · {selected_show.time} · {screen_name} · "
            f"Show {selected_show.show_id}"
        )
        metrics = st.columns(4)
        metrics[0].metric("Capacity", report["capacity"])
        metrics[1].metric("Seats booked", report["booked"])
        metrics[2].metric("Seats available", report["available"])
        metrics[3].metric("Revenue", f"Rs. {report['revenue']:,.2f}")
        st.progress(
            report["booked"] / report["capacity"],
            text=f"{report['booked']} of {report['capacity']} seats booked",
        )
        st.markdown("### Occupancy")
        st.bar_chart(
            [
                {"Seat status": "Booked", "Seats": report["booked"]},
                {"Seat status": "Available", "Seats": report["available"]},
            ],
            x="Seat status",
            y="Seats",
            color="#ff5b5f",
        )
