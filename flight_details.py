import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import random
from seat_selection import open_seat_selection
import session

def open_flight_details(parent, flight_data, profile=None):
    if not session.CURRENT_USER_EMAIL:
        messagebox.showerror("Login Required", "Please login first to continue.")
        return None

    details_window = ctk.CTkToplevel(parent)
    details_window.geometry("1200x900")
    details_window.minsize(1100, 820)
    details_window.title("SKYVORA - Flight Details")
    details_window.state("zoomed")
    details_window.transient(parent)
    details_window.lift()
    details_window.focus_force()

    if profile is None:
        profile = {}

    profile_name = profile.get("name", "Dishank Patel")
    profile_badge_text = profile.get(
        "badge_text",
        "".join([part[0] for part in profile_name.split()[:2]]).upper() or "U",
    )
    profile_badge_color = profile.get(
        "badge_color",
        random.choice(["#0b3c8c", "#1d3557", "#2a9d8f", "#e76f51", "#457b9d"]),
    )
    profile_email = profile.get("email")
    passenger_count = profile.get("passenger_count", 1)
    is_round_trip = str(flight_data.get("trip_type", "One Way")) == "Round Trip"
    return_flight = flight_data.get("return_flight", {}) if is_round_trip else {}
    onward_price = float(flight_data.get("price", 0.0))
    return_price = float(return_flight.get("price", 0.0)) if is_round_trip else 0.0
    total_price = float(flight_data.get("total_price", onward_price + return_price))

    def go_home():
        root = details_window._root()

        details_window.destroy()

        if isinstance(parent, ctk.CTkToplevel) and parent.winfo_exists():
            parent.destroy()

        if root is not None and root.winfo_exists():
            root.deiconify()
            root.lift()
            root.focus_force()

    def on_close_details():
        details_window.destroy()
        if parent is not None and parent.winfo_exists():
            parent.deiconify()
            parent.lift()
            parent.focus_force()
            return

        root = details_window._root()
        if root is not None and root.winfo_exists():
            root.deiconify()
            root.lift()
            root.focus_force()

    details_window.protocol("WM_DELETE_WINDOW", on_close_details)

    # ================= NAVBAR =================
    navbar = ctk.CTkFrame(details_window, height=80, fg_color="white")
    navbar.pack(fill="x")
    navbar.pack_propagate(False)

    ctk.CTkButton(
        navbar,
        text="< Back",
        width=90,
        fg_color="transparent",
        text_color="#0b3c8c",
        command=on_close_details,
    ).pack(side="left", padx=(20, 8))

    ctk.CTkLabel(
        navbar,
        text="SKYVORA",
        font=("Arial", 28, "bold"),
        text_color="#0b3c8c",
    ).pack(side="left", padx=24)

    logo_widget = navbar.winfo_children()[1]
    logo_widget.configure(cursor="hand2")
    logo_widget.bind("<Button-1>", lambda _e: go_home())

    ctk.CTkButton(
        navbar,
        text="Home",
        fg_color="transparent",
        text_color="#0b3c8c",
        command=go_home,
    ).pack(side="left", padx=20)

    profile_frame = ctk.CTkFrame(navbar, fg_color="transparent")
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

    # ================= HEADER =================
    header = ctk.CTkLabel(details_window,
                          text="Flight Details",
                          font=("Arial", 26, "bold"))
    header.pack(pady=20)

    # ================= BASIC INFO =================
    info_frame = ctk.CTkFrame(details_window, corner_radius=15)
    info_frame.pack(fill="x", padx=40, pady=10)

    ctk.CTkLabel(info_frame,
                 text=f"Airline: {flight_data['airline']}",
                 font=("Arial", 18)).pack(anchor="w", padx=20, pady=5)

    ctk.CTkLabel(info_frame,
                 text=f"Departure: {flight_data['dep']}",
                 font=("Arial", 16)).pack(anchor="w", padx=20)

    ctk.CTkLabel(info_frame,
                 text=f"Arrival: {flight_data['arr']}",
                 font=("Arial", 16)).pack(anchor="w", padx=20)

    if is_round_trip:
        ctk.CTkLabel(
            info_frame,
            text=f"Return Flight: {return_flight.get('airline', '--')}",
            font=("Arial", 16, "bold"),
            text_color="#0b3c8c",
        ).pack(anchor="w", padx=20, pady=(10, 0))
        ctk.CTkLabel(
            info_frame,
            text=f"Return Departure: {return_flight.get('dep', '--')}",
            font=("Arial", 16),
        ).pack(anchor="w", padx=20)
        ctk.CTkLabel(
            info_frame,
            text=f"Return Arrival: {return_flight.get('arr', '--')}",
            font=("Arial", 16),
        ).pack(anchor="w", padx=20)

    # ================= LAYOVER DETAILS =================
    layover_frame = ctk.CTkFrame(details_window, corner_radius=15)
    layover_frame.pack(fill="x", padx=40, pady=10)

    ctk.CTkLabel(layover_frame,
                 text="Layover Details",
                 font=("Arial", 18, "bold")).pack(anchor="w", padx=20, pady=5)

    ctk.CTkLabel(layover_frame,
                 text="Non-stop Flight",
                 font=("Arial", 14)).pack(anchor="w", padx=20)

    # ================= BAGGAGE POLICY =================
    baggage_frame = ctk.CTkFrame(details_window, corner_radius=15)
    baggage_frame.pack(fill="x", padx=40, pady=10)

    ctk.CTkLabel(baggage_frame,
                 text="Baggage Policy",
                 font=("Arial", 18, "bold")).pack(anchor="w", padx=20, pady=5)

    ctk.CTkLabel(baggage_frame,
                 text="Cabin: 7kg",
                 font=("Arial", 14)).pack(anchor="w", padx=20)

    ctk.CTkLabel(baggage_frame,
                 text="Check-in: 15kg",
                 font=("Arial", 14)).pack(anchor="w", padx=20)

    # ================= CANCELLATION POLICY =================
    cancel_frame = ctk.CTkFrame(details_window, corner_radius=15)
    cancel_frame.pack(fill="x", padx=40, pady=10)

    ctk.CTkLabel(cancel_frame,
                 text="Cancellation Policy",
                 font=("Arial", 18, "bold")).pack(anchor="w", padx=20, pady=5)

    ctk.CTkLabel(cancel_frame,
                 text="Free cancellation within 24 hours.",
                 font=("Arial", 14)).pack(anchor="w", padx=20)

    # ================= FARE BREAKDOWN =================
    fare_frame = ctk.CTkFrame(details_window, corner_radius=15)
    fare_frame.pack(fill="x", padx=40, pady=10)

    base_fare = total_price * 0.85
    taxes = total_price * 0.15

    ctk.CTkLabel(fare_frame,
                 text="Fare Breakdown",
                 font=("Arial", 18, "bold")).pack(anchor="w", padx=20, pady=5)

    ctk.CTkLabel(
        fare_frame,
        text=f"Base Fare: Rs {round(base_fare,2)}",
        font=("Arial", 14),
    ).pack(anchor="w", padx=20)

    ctk.CTkLabel(
        fare_frame,
        text=f"Taxes & Fees: Rs {round(taxes,2)}",
        font=("Arial", 14),
    ).pack(anchor="w", padx=20)

    if is_round_trip:
        ctk.CTkLabel(
            fare_frame,
            text=f"Onward Fare: Rs {round(onward_price,2)}",
            font=("Arial", 14),
        ).pack(anchor="w", padx=20)
        ctk.CTkLabel(
            fare_frame,
            text=f"Return Fare: Rs {round(return_price,2)}",
            font=("Arial", 14),
        ).pack(anchor="w", padx=20)

    ctk.CTkLabel(
        fare_frame,
        text=f"Total Fare: Rs {round(total_price,2)}",
        font=("Arial", 16, "bold"),
        text_color="red",
    ).pack(anchor="w", padx=20, pady=5)

    def go_to_seat_selection():
        open_seat_selection(
            details_window,
            flight_data,
            {
                "email": profile_email,
                "passenger_count": passenger_count,
                "name": profile_name,
                "badge_text": profile_badge_text,
                "badge_color": profile_badge_color,
            },
        )
        details_window.withdraw()

    # ================= BOOK BUTTON =================
    ctk.CTkButton(
        details_window,
        text="Book Now",
        fg_color="#17a2b8",
        width=300,
        height=45,
        command=go_to_seat_selection,
    ).pack(pady=30)


