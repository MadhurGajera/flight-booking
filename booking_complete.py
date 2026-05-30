import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import os

import session
from my_booking import open_my_booking_page


def open_booking_complete(parent, booking_data, profile=None):
    if not session.CURRENT_USER_EMAIL:
        messagebox.showerror("Login Required", "Please login first to continue.")
        return None

    done_window = ctk.CTkToplevel(parent)
    done_window.geometry("1180x860")
    done_window.minsize(1040, 760)
    done_window.title("SKYVORA - Booking Completed")
    done_window.state("zoomed")
    done_window.lift()
    done_window.focus_force()

    if profile is None:
        profile = {}

    profile_name = profile.get("name", "User")
    profile_badge_text = profile.get("badge_text", "U")
    profile_badge_color = profile.get("badge_color", "#0b3c8c")

    booking_id = booking_data.get("booking_id", "BK-NA")
    departure = booking_data.get("departure", "--")
    arrival = booking_data.get("arrival", "--")
    airline = booking_data.get("airline", "SKYVORA")
    trip_type = booking_data.get("trip_type", "One Way")
    is_round_trip = trip_type == "Round Trip"
    return_departure = booking_data.get("return_departure", "--")
    return_arrival = booking_data.get("return_arrival", "--")
    return_airline = booking_data.get("return_airline", "--")
    passengers = booking_data.get("passengers", [])
    amount = booking_data.get("amount", "0")
    receipt_pdf_path = booking_data.get("receipt_pdf_path")
    email = booking_data.get("email", session.CURRENT_USER_EMAIL or "--")

    if isinstance(passengers, list):
        passenger_count = len(passengers) if passengers else 1
        seats = [str(p.get("seat_number", "--")) for p in passengers]
    else:
        passenger_count = 1
        seats = ["--"]

    seat_text = ", ".join(seats) if seats else "--"
    if is_round_trip:
        route_text = f"{departure} to {arrival} | {return_departure} to {return_arrival}"
    else:
        route_text = f"{departure} to {arrival}"

    def go_home():
        root = done_window._root()
        done_window.destroy()
        if parent is not None and parent.winfo_exists():
            parent.destroy()
        if root is not None and root.winfo_exists():
            root.deiconify()
            root.lift()
            root.focus_force()

    def print_receipt():
        if receipt_pdf_path and os.path.exists(receipt_pdf_path):
            try:
                os.startfile(receipt_pdf_path)
            except Exception as err:
                messagebox.showerror("Print Error", f"Could not open receipt file: {err}")
        else:
            messagebox.showwarning("Receipt Missing", "Receipt file not found.")

    def open_my_bookings():
        open_my_booking_page(
            done_window,
            {
                "name": profile_name,
                "badge_text": profile_badge_text,
                "badge_color": profile_badge_color,
            },
        )
        done_window.withdraw()

    def on_close_done():
        done_window.destroy()
        if parent is not None and parent.winfo_exists():
            parent.deiconify()
            parent.lift()
            parent.focus_force()
            return
        root = done_window._root()
        if root is not None and root.winfo_exists():
            root.deiconify()
            root.lift()
            root.focus_force()

    done_window.protocol("WM_DELETE_WINDOW", on_close_done)

    navbar = ctk.CTkFrame(done_window, height=80, fg_color="white")
    navbar.pack(fill="x")
    navbar.pack_propagate(False)

    ctk.CTkButton(
        navbar,
        text="< Back",
        width=90,
        fg_color="transparent",
        text_color="#0b3c8c",
        command=on_close_done,
    ).pack(side="left", padx=(20, 8))

    ctk.CTkLabel(
        navbar,
        text="SKYVORA",
        font=("Arial", 30, "bold"),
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

    body = ctk.CTkScrollableFrame(done_window, fg_color="#f1f5f9")
    body.pack(fill="both", expand=True, padx=16, pady=16)

    top_card = ctk.CTkFrame(body, corner_radius=18, fg_color="white")
    top_card.pack(fill="x", padx=10, pady=(4, 14))

    ctk.CTkLabel(
        top_card,
        text="Your Flight Booking Is Confirmed.",
        font=("Arial", 42, "bold"),
        text_color="#0b3c8c",
    ).pack(pady=(0, 10))

    ctk.CTkLabel(
        top_card,
        text=f"Booking ID #{booking_id} | {airline} | {route_text}",
        font=("Arial", 18),
        text_color="#5a6782",
    ).pack(pady=(0, 24))

    summary = ctk.CTkFrame(body, corner_radius=18, fg_color="white")
    summary.pack(fill="x", padx=10, pady=8)

    ctk.CTkLabel(
        summary,
        text=f"Booking Summary (#{booking_id})",
        font=("Arial", 34, "bold"),
        text_color="#0b3c8c",
    ).pack(pady=(24, 20))

    content = ctk.CTkFrame(summary, fg_color="transparent")
    content.pack(fill="x", padx=30, pady=(0, 20))

    left = ctk.CTkFrame(content, fg_color="transparent")
    left.pack(side="left", fill="both", expand=True, padx=(0, 14))
    right = ctk.CTkFrame(content, fg_color="transparent")
    right.pack(side="right", fill="both", expand=True, padx=(14, 0))

    for title, value in [
        ("Airline", airline),
        ("Passengers", str(passenger_count)),
        ("Seats", seat_text),
        ("Total Payment", f"Rs {amount}"),
        ("Date & Time", datetime.now().strftime("%d %b %Y %I:%M %p")),
    ]:
        row = ctk.CTkFrame(left, fg_color="transparent")
        row.pack(fill="x", pady=7)
        ctk.CTkLabel(row, text=title, width=170, anchor="w", font=("Arial", 19, "bold"), text_color="#163f89").pack(side="left")
        ctk.CTkLabel(row, text=value, anchor="w", font=("Arial", 19), text_color="#64748b").pack(side="left")

    for title, value, color in [
        ("Order Id", f"#{booking_id}", "#64748b"),
        ("Payment Status", "Completed", "#13a9b4"),
        ("Payment Method", "UPI", "#64748b"),
        ("Email", email, "#64748b"),
        ("PNR Route", route_text, "#64748b"),
    ]:
        row = ctk.CTkFrame(right, fg_color="transparent")
        row.pack(fill="x", pady=7)
        ctk.CTkLabel(row, text=title, width=180, anchor="w", font=("Arial", 19, "bold"), text_color="#163f89").pack(side="left")
        ctk.CTkLabel(row, text=value, anchor="w", font=("Arial", 19), text_color=color).pack(side="left")

    ctk.CTkLabel(
        summary,
        text="Note: Cancellation charges may apply from this point onward.",
        font=("Arial", 18, "bold"),
        text_color="#64748b",
    ).pack(pady=(8, 18))

    button_row = ctk.CTkFrame(summary, fg_color="transparent")
    button_row.pack(pady=(0, 26))

    ctk.CTkButton(
        button_row,
        text="Print Booking",
        fg_color="#24b9c4",
        hover_color="#1d9ea7",
        width=200,
        height=48,
        font=("Arial", 24, "bold"),
        command=print_receipt,
    ).pack(side="left", padx=10)

    ctk.CTkButton(
        button_row,
        text="Book More Now",
        fg_color="#0ea5e9",
        hover_color="#0284c7",
        width=220,
        height=48,
        font=("Arial", 24, "bold"),
        command=go_home,
    ).pack(side="left", padx=10)

    ctk.CTkButton(
        button_row,
        text="My Booking",
        fg_color="#0b3c8c",
        hover_color="#0a3478",
        width=200,
        height=48,
        font=("Arial", 24, "bold"),
        command=open_my_bookings,
    ).pack(side="left", padx=10)

    return done_window
