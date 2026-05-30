import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from PIL import Image
import os
import random
import re

from db import cursor, conn
from payment_page import open_payment_page
import session


def open_passenger_detail(parent, flight_data, profile=None):
    if not session.CURRENT_USER_EMAIL:
        messagebox.showerror("Login Required", "Please login first to continue.")
        return None

    booking_window = ctk.CTkToplevel(parent)
    booking_window.geometry("1280x860")
    booking_window.minsize(1160, 760)
    booking_window.title("SKYVORA - Passenger Details")
    booking_window.state("zoomed")
    booking_window.lift()
    booking_window.focus_force()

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
    selected_seats = profile.get("selected_seats", [])
    selected_return_seats = profile.get("selected_return_seats", [])
    if not isinstance(selected_seats, list):
        selected_seats = []
    if not isinstance(selected_return_seats, list):
        selected_return_seats = []
    is_round_trip = str(profile.get("trip_type", flight_data.get("trip_type", "One Way"))) == "Round Trip"
    return_flight = profile.get("return_flight", flight_data.get("return_flight", {})) if is_round_trip else {}
    onward_price = float(flight_data.get("price", 0.0))
    return_price = float(return_flight.get("price", 0.0)) if is_round_trip else 0.0
    total_per_passenger = float(profile.get("total_price", flight_data.get("total_price", onward_price + return_price)))
    try:
        passenger_count = max(1, min(4, int(passenger_count)))
    except (ValueError, TypeError):
        passenger_count = 1

    default_booking_id = datetime.now().strftime("BK%Y%m%d%H%M%S")

    def go_home():
        root = booking_window._root()
        booking_window.destroy()
        if parent is not None and parent.winfo_exists():
            parent.destroy()
        if root is not None and root.winfo_exists():
            root.deiconify()
            root.lift()
            root.focus_force()

    def on_close_booking():
        booking_window.destroy()
        if parent is not None and parent.winfo_exists():
            parent.deiconify()
            parent.lift()
            parent.focus_force()

    booking_window.protocol("WM_DELETE_WINDOW", on_close_booking)

    # ================= NAVBAR =================
    navbar = ctk.CTkFrame(booking_window, height=80, fg_color="white")
    navbar.pack(fill="x")
    navbar.pack_propagate(False)

    ctk.CTkButton(
        navbar,
        text="< Back",
        width=90,
        fg_color="transparent",
        text_color="#0b3c8c",
        command=on_close_booking,
    ).pack(side="left", padx=(20, 8))

    ctk.CTkLabel(
        navbar,
        text="✈SKYVORA",
        font=("Arial", 30, "bold"),
        text_color="#0b3c8c",
    ).pack(side="left", padx=40)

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

    # ================= BODY =================
    body = ctk.CTkFrame(booking_window, fg_color="#eef2f7")
    body.pack(fill="both", expand=True, padx=16, pady=16)

    left_panel = ctk.CTkScrollableFrame(body, fg_color="transparent")
    left_panel.pack(side="left", fill="both", expand=True, padx=(0, 12))

    right_panel = ctk.CTkFrame(body, width=420, corner_radius=16, fg_color="white")
    right_panel.pack(side="right", fill="y")
    right_panel.pack_propagate(False)

    # Shared booking block
    booking_card = ctk.CTkFrame(left_panel, corner_radius=16, fg_color="white")
    booking_card.pack(fill="x", padx=8, pady=8)

    ctk.CTkLabel(
        booking_card,
        text=f"Passenger Details ({passenger_count})",
        font=("Arial", 30, "bold"),
        text_color="#123a8d",
    ).grid(row=0, column=0, columnspan=2, sticky="w", padx=24, pady=(20, 16))

    ctk.CTkLabel(
        booking_card,
        text="Booking ID",
        font=("Arial", 14, "bold"),
        text_color="#123a8d",
    ).grid(row=1, column=0, sticky="w", padx=24, pady=(0, 6))

    booking_id_entry = ctk.CTkEntry(booking_card, width=390, height=42, placeholder_text="Booking ID")
    booking_id_entry.grid(row=2, column=0, padx=24, pady=(0, 16), sticky="w")
    booking_id_entry.insert(0, default_booking_id)

    passenger_forms = []

    for idx in range(passenger_count):
        card = ctk.CTkFrame(left_panel, corner_radius=16, fg_color="white")
        card.pack(fill="x", padx=8, pady=8)

        ctk.CTkLabel(
            card,
            text=f"Passenger {idx + 1}",
            font=("Arial", 22, "bold"),
            text_color="#123a8d",
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=24, pady=(16, 12))

        seat_number = selected_seats[idx] if idx < len(selected_seats) else "Not Selected"
        return_seat_number = selected_return_seats[idx] if idx < len(selected_return_seats) else seat_number
        seat_label = (
            f"Onward: {seat_number} | Return: {return_seat_number}"
            if is_round_trip
            else f"Seat: {seat_number}"
        )
        ctk.CTkLabel(
            card,
            text=seat_label,
            font=("Arial", 13, "bold"),
            text_color="#16a34a",
        ).grid(row=0, column=1, sticky="e", padx=24, pady=(16, 12))

        ctk.CTkLabel(card, text="Title", font=("Arial", 14, "bold"), text_color="#123a8d").grid(
            row=1, column=0, sticky="w", padx=24, pady=(0, 6)
        )
        ctk.CTkLabel(card, text="Gender", font=("Arial", 14, "bold"), text_color="#123a8d").grid(
            row=1, column=1, sticky="w", padx=16, pady=(0, 6)
        )

        title_combo = ctk.CTkComboBox(card, width=390, height=42, values=["Select Title", "Mr", "Ms", "Mrs", "Dr"])
        title_combo.set("Select Title")
        title_combo.grid(row=2, column=0, padx=24, pady=(0, 12), sticky="w")

        gender_combo = ctk.CTkComboBox(
            card,
            width=390,
            height=42,
            values=["Select Gender", "Male", "Female", "Other"],
        )
        gender_combo.set("Select Gender")
        gender_combo.grid(row=2, column=1, padx=16, pady=(0, 12), sticky="w")

        def on_title_change(selected_title, gender_field=gender_combo):
            if selected_title == "Mr":
                gender_field.set("Male")
            elif selected_title in ("Ms", "Mrs"):
                gender_field.set("Female")

        title_combo.configure(command=on_title_change)

        ctk.CTkLabel(card, text="First Name", font=("Arial", 14, "bold"), text_color="#123a8d").grid(
            row=3, column=0, sticky="w", padx=24, pady=(0, 6)
        )
        ctk.CTkLabel(card, text="Last Name", font=("Arial", 14, "bold"), text_color="#123a8d").grid(
            row=3, column=1, sticky="w", padx=16, pady=(0, 6)
        )

        first_name_entry = ctk.CTkEntry(card, width=390, height=42, placeholder_text="First Name")
        first_name_entry.grid(row=4, column=0, padx=24, pady=(0, 12), sticky="w")
        last_name_entry = ctk.CTkEntry(card, width=390, height=42, placeholder_text="Last Name")
        last_name_entry.grid(row=4, column=1, padx=16, pady=(0, 12), sticky="w")

        ctk.CTkLabel(card, text="Age", font=("Arial", 14, "bold"), text_color="#123a8d").grid(
            row=5, column=0, sticky="w", padx=24, pady=(0, 6)
        )
        ctk.CTkLabel(card, text="Nationality", font=("Arial", 14, "bold"), text_color="#123a8d").grid(
            row=5, column=1, sticky="w", padx=16, pady=(0, 6)
        )

        age_entry = ctk.CTkEntry(card, width=390, height=42, placeholder_text="Age")
        age_entry.grid(row=6, column=0, padx=24, pady=(0, 12), sticky="w")

        nationality_combo = ctk.CTkComboBox(
            card,
            width=390,
            height=42,
            values=["Select Nationality", "India", "United States", "Other Countries"],
        )
        nationality_combo.set("Select Nationality")
        nationality_combo.grid(row=6, column=1, padx=16, pady=(0, 12), sticky="w")

        ctk.CTkLabel(card, text="Passport Number", font=("Arial", 14, "bold"), text_color="#123a8d").grid(
            row=7, column=0, sticky="w", padx=24, pady=(0, 6)
        )

        passport_entry = ctk.CTkEntry(card, width=390, height=42, placeholder_text="Passport Number")
        passport_entry.grid(row=8, column=0, padx=24, pady=(0, 18), sticky="w")

        passenger_forms.append(
            {
                "title": title_combo,
                "gender": gender_combo,
                "first_name": first_name_entry,
                "last_name": last_name_entry,
                "age": age_entry,
                "nationality": nationality_combo,
                "passport_number": passport_entry,
            }
        )

    def validate_passport(passport, nationality):
        if nationality == "United States":
            return re.fullmatch(r"[A-Z][0-9]{8}", passport) is not None
        if nationality == "India":
            return re.fullmatch(r"[A-Z][0-9]{7}", passport) is not None
        return re.fullmatch(r"[A-Z0-9]{8,9}", passport) is not None

    def submit_details():
        booking_id = booking_id_entry.get().strip()
        if not booking_id:
            messagebox.showerror("Validation Error", "Booking ID is required.")
            return

        passenger_rows = []
        for index, form in enumerate(passenger_forms, start=1):
            row = {
                "title": form["title"].get().strip(),
                "first_name": form["first_name"].get().strip(),
                "last_name": form["last_name"].get().strip(),
                "age": form["age"].get().strip(),
                "gender": form["gender"].get().strip(),
                "passport_number": form["passport_number"].get().strip().upper(),
                "nationality": form["nationality"].get().strip(),
                "seat_number": selected_seats[index - 1] if index - 1 < len(selected_seats) else "Not Selected",
                "return_seat_number": (
                    selected_return_seats[index - 1]
                    if index - 1 < len(selected_return_seats)
                    else (selected_seats[index - 1] if index - 1 < len(selected_seats) else "Not Selected")
                ),
            }

            if row["title"] == "Mr":
                row["gender"] = "Male"
            elif row["title"] in ("Ms", "Mrs"):
                row["gender"] = "Female"

            if (
                row["title"] == "Select Title"
                or not row["first_name"]
                or not row["last_name"]
                or not row["age"]
                or row["gender"] == "Select Gender"
                or not row["passport_number"]
                or row["nationality"] == "Select Nationality"
            ):
                messagebox.showerror("Validation Error", f"Please fill all fields for Passenger {index}.")
                return

            try:
                age_value = int(row["age"])
                if age_value <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Validation Error", f"Passenger {index}: Age must be a positive number.")
                return

            if not validate_passport(row["passport_number"], row["nationality"]):
                messagebox.showerror("Validation Error", f"Passenger {index}: Invalid passport format.")
                return

            row["age"] = age_value
            passenger_rows.append(row)

        try:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS passenger_details (
                    passenger_id INT AUTO_INCREMENT PRIMARY KEY,
                    booking_id VARCHAR(50) NOT NULL,
                    title VARCHAR(20) NOT NULL,
                    first_name VARCHAR(100) NOT NULL,
                    last_name VARCHAR(100) NOT NULL,
                    age INT NOT NULL,
                    gender VARCHAR(20) NOT NULL,
                    passport_number VARCHAR(50) NOT NULL,
                    nationality VARCHAR(100) NOT NULL
                )
                """
            )

            for row in passenger_rows:
                cursor.execute(
                    """
                    INSERT INTO passenger_details (
                        booking_id, title, first_name, last_name, age,
                        gender, passport_number, nationality
                    ) VALUES (?,?,?,?,?,?,?,?)
                    """,
                    (
                        booking_id,
                        row["title"],
                        row["first_name"],
                        row["last_name"],
                        row["age"],
                        row["gender"],
                        row["passport_number"],
                        row["nationality"],
                    ),
                )

            conn.commit()
            messagebox.showinfo("Success", f"{len(passenger_rows)} passenger details saved in database.")

            lead = passenger_rows[0]
            total_amount = total_per_passenger * len(passenger_rows)
            open_payment_page(
                booking_window,
                {
                    "booking_id": booking_id,
                    "amount": total_amount,
                    "airline": flight_data.get("airline", "SKYVORA"),
                    "email": profile_email,
                    "passengers": passenger_rows,
                    "passenger_title": lead["title"],
                    "passenger_first_name": lead["first_name"],
                    "passenger_last_name": lead["last_name"],
                    "passenger_age": lead["age"],
                    "passenger_gender": lead["gender"],
                    "passport_number": lead["passport_number"],
                    "nationality": lead["nationality"],
                    "seat_number": lead["seat_number"],
                    "return_seat_number": lead["return_seat_number"],
                    "departure": flight_data.get("dep", "--"),
                    "arrival": flight_data.get("arr", "--"),
                    "trip_type": "Round Trip" if is_round_trip else "One Way",
                    "return_departure": return_flight.get("dep", "--") if is_round_trip else "--",
                    "return_arrival": return_flight.get("arr", "--") if is_round_trip else "--",
                    "return_airline": return_flight.get("airline", "--") if is_round_trip else "--",
                    "onward_price": onward_price,
                    "return_price": return_price,
                    "flight_class": "Economy",
                    "flight_type": "Round Trip" if is_round_trip else "One Way",
                    "adults": str(len(passenger_rows)),
                },
                {
                    "email": profile_email,
                    "name": profile_name,
                    "badge_text": profile_badge_text,
                    "badge_color": profile_badge_color,
                },
            )
            booking_window.withdraw()

        except Exception as e:
            messagebox.showerror("Database Error", f"Could not save details: {e}")

    ctk.CTkButton(
        booking_card,
        text="Save Passenger Details",
        fg_color="#16b6c9",
        hover_color="#1395a4",
        width=240,
        height=42,
        command=submit_details,
    ).grid(row=3, column=0, padx=24, pady=(0, 20), sticky="w")

    # ================= RIGHT SUMMARY =================
    ctk.CTkLabel(
        right_panel,
        text="Booking Summary",
        font=("Arial", 24, "bold"),
        text_color="#123a8d",
    ).pack(anchor="w", padx=24, pady=(20, 16))

    image_path = os.path.join(os.path.dirname(__file__), "02.jpg")
    if os.path.exists(image_path):
        summary_img = ctk.CTkImage(light_image=Image.open(image_path), size=(360, 220))
        booking_window.summary_img = summary_img
        ctk.CTkLabel(right_panel, text="", image=summary_img).pack(padx=24, pady=(0, 16))

    ctk.CTkLabel(
        right_panel,
        text=f"{flight_data.get('airline', 'Flight')} Summary",
        font=("Arial", 20, "bold"),
        text_color="#123a8d",
    ).pack(anchor="w", padx=24)

    ctk.CTkLabel(
        right_panel,
        text=f"Passengers: {passenger_count}",
        font=("Arial", 14, "bold"),
        text_color="#123a8d",
    ).pack(anchor="w", padx=24, pady=(6, 2))

    ctk.CTkLabel(
        right_panel,
        text=(
            f"Seats: {', '.join(selected_seats)}"
            if not is_round_trip
            else "Seats (Onward/Return): "
            + ", ".join(
                f"{selected_seats[i] if i < len(selected_seats) else '--'}/"
                f"{selected_return_seats[i] if i < len(selected_return_seats) else (selected_seats[i] if i < len(selected_seats) else '--')}"
                for i in range(passenger_count)
            )
        ),
        font=("Arial", 14),
        text_color="#16a34a",
    ).pack(anchor="w", padx=24, pady=(2, 6))

    ctk.CTkLabel(
        right_panel,
        text=f"Departure: {flight_data.get('dep', '--')}",
        font=("Arial", 14),
        text_color="#6f7e9c",
    ).pack(anchor="w", padx=24, pady=(4, 2))

    ctk.CTkLabel(
        right_panel,
        text=f"Arrival: {flight_data.get('arr', '--')}",
        font=("Arial", 14),
        text_color="#6f7e9c",
    ).pack(anchor="w", padx=24, pady=(0, 10))

    subtotal = total_per_passenger * passenger_count
    discount = round(subtotal * 0.05, 2)
    taxes = round(subtotal * 0.10, 2)
    total = round(subtotal - discount + taxes, 2)

    ctk.CTkLabel(
        right_panel,
        text=f"Sub Total: Rs {subtotal:,.2f}",
        font=("Arial", 14),
        text_color="#6f7e9c",
    ).pack(anchor="w", padx=24, pady=2)
    ctk.CTkLabel(
        right_panel,
        text=f"Discount: Rs {discount:,.2f}",
        font=("Arial", 14),
        text_color="#6f7e9c",
    ).pack(anchor="w", padx=24, pady=2)
    ctk.CTkLabel(
        right_panel,
        text=f"Taxes: Rs {taxes:,.2f}",
        font=("Arial", 14),
        text_color="#6f7e9c",
    ).pack(anchor="w", padx=24, pady=2)
    ctk.CTkLabel(
        right_panel,
        text=f"You Pay: Rs {total:,.2f}",
        font=("Arial", 16, "bold"),
        text_color="#ff5e5e",
    ).pack(anchor="w", padx=24, pady=(10, 2))
