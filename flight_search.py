import customtkinter as ctk
import requests
from datetime import datetime
from tkinter import messagebox
from flight_details import open_flight_details
import random
import session

# ================= API CONFIG =================
AVIATIONSTACK_API_KEY = "de1fbba43c2837fb0719a164880e4b24"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


def maximize_window(win):
    try:
        win.state("zoomed")
    except Exception:
        pass

    win.update_idletasks()

    screen_w = win.winfo_screenwidth()
    screen_h = win.winfo_screenheight()

    win.geometry(f"{screen_w}x{screen_h}+0+0")


def open_flight_page(parent, search_data):

    if not session.CURRENT_USER_EMAIL:
        messagebox.showerror(
            "Login Required",
            "Please login first to continue."
        )
        return None

    parent.withdraw()

    results_window = ctk.CTkToplevel(parent)

    results_window.geometry("1400x800")
    results_window.title("SKYVORA - Flight Results")

    maximize_window(results_window)

    email = session.CURRENT_USER_EMAIL

    default_name = email.split("@")[0].replace(".", " ").title()

    profile_name = default_name

    profile_badge_text = profile_name[0].upper()

    profile_badge_color = random.choice([
        "#0b3c8c",
        "#1d3557",
        "#2a9d8f",
        "#e76f51",
        "#457b9d"
    ])

    try:
        passenger_count = int(
            str(search_data.get("passenger", "1")).split()[0]
        )
    except:
        passenger_count = 1

    def on_close_results_window():

        results_window.destroy()

        if parent.winfo_exists():
            parent.deiconify()
            parent.lift()
            parent.focus_force()

    results_window.protocol(
        "WM_DELETE_WINDOW",
        on_close_results_window
    )

    # ================= NAVBAR =================
    navbar = ctk.CTkFrame(
        results_window,
        height=80,
        fg_color="white"
    )

    navbar.pack(fill="x")
    navbar.pack_propagate(False)

    ctk.CTkButton(
        navbar,
        text="< Back",
        width=90,
        fg_color="transparent",
        text_color="#0b3c8c",
        command=on_close_results_window,
    ).pack(side="left", padx=(20, 8))

    ctk.CTkLabel(
        navbar,
        text="SKYVORA",
        font=("Arial", 28, "bold"),
        text_color="#0b3c8c",
    ).pack(side="left", padx=24)

    profile_frame = ctk.CTkFrame(
        navbar,
        fg_color="transparent"
    )

    profile_frame.pack(side="right", padx=30)

    ctk.CTkLabel(
        profile_frame,
        text=profile_name,
        font=("Arial", 16, "bold"),
        text_color="#0b3c8c",
    ).pack(side="left", padx=(0, 10))

    ctk.CTkLabel(
        profile_frame,
        text=profile_badge_text,
        width=34,
        height=34,
        corner_radius=17,
        fg_color=profile_badge_color,
        text_color="white",
        font=("Arial", 13, "bold"),
    ).pack(side="left")

    # ================= MAIN FRAME =================
    main_frame = ctk.CTkFrame(
        results_window,
        fg_color="#f5f7fa"
    )

    main_frame.pack(fill="both", expand=True)

    # ================= FILTER PANEL =================
    filter_frame = ctk.CTkFrame(
        main_frame,
        width=300,
        fg_color="white",
        corner_radius=15
    )

    filter_frame.pack(
        side="left",
        fill="y",
        padx=20,
        pady=20
    )

    filter_frame.pack_propagate(False)

    ctk.CTkLabel(
        filter_frame,
        text="Filters",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    ctk.CTkLabel(
        filter_frame,
        text="Airlines",
        font=("Arial", 16)
    ).pack(anchor="w", padx=20)

    airline_filter = ctk.CTkComboBox(
        filter_frame,
        values=["All Airlines"]
    )

    airline_filter.set("All Airlines")

    airline_filter.pack(
        padx=20,
        pady=10,
        fill="x"
    )

    # ================= RESULTS SECTION =================
    results_frame = ctk.CTkFrame(
        main_frame,
        fg_color="transparent"
    )

    results_frame.pack(
        side="left",
        fill="both",
        expand=True,
        pady=20
    )

    top_bar = ctk.CTkFrame(
        results_frame,
        fg_color="transparent"
    )

    top_bar.pack(fill="x", padx=10)

    results_label = ctk.CTkLabel(
        top_bar,
        text="Loading Flights...",
        font=("Arial", 18, "bold")
    )

    results_label.pack(side="left")

    sort_combo = ctk.CTkComboBox(
        top_bar,
        values=[
            "Price Low to High",
            "Price High to Low"
        ]
    )

    sort_combo.set("Price Low to High")

    sort_combo.pack(side="right")

    scroll_frame = ctk.CTkScrollableFrame(
        results_frame,
        fg_color="transparent"
    )

    scroll_frame.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    # ================= FETCH FLIGHTS =================
    def fetch_live_flights(
        origin_code,
        destination_code,
        departure_date,
        leg_name
    ):

        try:

            url = "http://api.aviationstack.com/v1/flights"

            params = {
                "access_key": AVIATIONSTACK_API_KEY,
                "dep_iata": origin_code.upper(),
                "arr_iata": destination_code.upper(),
            }

            response = requests.get(url, params=params)

            data = response.json()

            flights = []

            if "data" not in data:
                print("API Error:", data)
                return []

            for item in data["data"][:20]:

                airline_name = item.get(
                    "airline",
                    {}
                ).get(
                    "name",
                    "Unknown Airline"
                )

                departure = item.get("departure", {})
                arrival = item.get("arrival", {})

                dep_time_raw = departure.get("scheduled")
                arr_time_raw = arrival.get("scheduled")

                try:
                    dep_time = datetime.fromisoformat(
                        dep_time_raw.replace("Z", "+00:00")
                    ).strftime("%d %b %Y %I:%M %p")
                except:
                    dep_time = "N/A"

                try:
                    arr_time = datetime.fromisoformat(
                        arr_time_raw.replace("Z", "+00:00")
                    ).strftime("%d %b %Y %I:%M %p")
                except:
                    arr_time = "N/A"

                status = item.get(
                    "flight_status",
                    "Scheduled"
                )

                fake_price = random.randint(
                    3500,
                    15000
                )

                flights.append(
                    {
                        "airline": airline_name,
                        "dep": dep_time,
                        "arr": arr_time,
                        "status": status.title(),
                        "price": fake_price,
                        "from": origin_code,
                        "to": destination_code,
                        "date": departure_date,
                        "leg": leg_name,
                    }
                )

            return flights

        except Exception as e:

            print("API Error:", e)

            return []

    # ================= BOOKING =================
    def open_one_way_booking(flight):

        open_flight_details(
            results_window,
            flight,
            {
                "email": email,
                "passenger_count": passenger_count,
                "name": profile_name,
                "badge_text": profile_badge_text,
                "badge_color": profile_badge_color,
            },
        )

    # ================= RENDER CARDS =================
    def render_flight_cards(container, flights):

        for widget in container.winfo_children():
            widget.destroy()

        if not flights:

            ctk.CTkLabel(
                container,
                text="No Flights Found",
                font=("Arial", 16, "bold"),
                text_color="gray"
            ).pack(pady=20)

            return

        for flight in flights:

            card = ctk.CTkFrame(
                container,
                height=120,
                corner_radius=15,
                fg_color="white"
            )

            card.pack(
                fill="x",
                pady=10,
                padx=5
            )

            left = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            left.pack(side="left", padx=20)

            ctk.CTkLabel(
                left,
                text=flight["airline"],
                font=("Arial", 18, "bold"),
                text_color="#0b3c8c",
            ).pack(anchor="w")

            ctk.CTkLabel(
                left,
                text=f'{flight["dep"]} -> {flight["arr"]}',
                font=("Arial", 14),
            ).pack(anchor="w")

            ctk.CTkLabel(
                left,
                text=f'Status: {flight["status"]}',
                font=("Arial", 12),
                text_color="gray",
            ).pack(anchor="w")

            right = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            right.pack(side="right", padx=30)

            ctk.CTkLabel(
                right,
                text=f'Rs {flight["price"]}',
                font=("Arial", 20, "bold"),
                text_color="#e63946",
            ).pack()

            ctk.CTkButton(
                right,
                text="Book Now",
                fg_color="#17a2b8",
                command=lambda f=flight: open_one_way_booking(f),
            ).pack(pady=10)

    # ================= GET FLIGHTS =================
    outbound_flights = fetch_live_flights(
        search_data["from"],
        search_data["to"],
        search_data["date"],
        "outbound"
    )

    if not outbound_flights:

        results_label.configure(
            text="No Flights Found"
        )

    else:

        results_label.configure(
            text=f"{len(outbound_flights)} Flights Found"
        )

    unique_airlines = sorted({
        f["airline"]
        for f in outbound_flights
    })

    airline_filter.configure(
        values=["All Airlines"] + unique_airlines
    )

    outbound_section = ctk.CTkFrame(
        scroll_frame,
        fg_color="transparent"
    )

    outbound_section.pack(
        fill="x",
        expand=True
    )

    def apply_filters():

        selected_airline = airline_filter.get()

        filtered_flights = list(outbound_flights)

        if (
            selected_airline
            and selected_airline != "All Airlines"
        ):

            filtered_flights = [
                f for f in filtered_flights
                if f["airline"] == selected_airline
            ]

        reverse_sort = (
            sort_combo.get()
            == "Price High to Low"
        )

        filtered_flights.sort(
            key=lambda x: x["price"],
            reverse=reverse_sort
        )

        results_label.configure(
            text=f"{len(filtered_flights)} Flights Found"
        )

        render_flight_cards(
            outbound_section,
            filtered_flights
        )

    ctk.CTkButton(
        filter_frame,
        text="Apply Filters",
        fg_color="#17a2b8",
        command=apply_filters,
    ).pack(pady=20)

    apply_filters()

    return results_window
