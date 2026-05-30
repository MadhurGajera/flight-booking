import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import sqlite3
import session


DB_NAME = "travel_plan.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def open_my_booking_page(parent, profile=None):

    if not session.CURRENT_USER_EMAIL:
        messagebox.showerror("Login Required", "Please login first to continue.")
        return None

    booking_window = ctk.CTkToplevel(parent)
    booking_window.geometry("1420x900")
    booking_window.title("SKYVORA - My Booking")
    booking_window.state("zoomed")

    profile = profile or {}

    profile_name = profile.get("name", session.CURRENT_USER_EMAIL.split("@")[0].title())

    def go_home():
        root = booking_window._root()
        booking_window.destroy()
        if parent:
            parent.destroy()
        if root:
            root.deiconify()

    def on_close():
        booking_window.destroy()
        if parent:
            parent.deiconify()

    booking_window.protocol("WM_DELETE_WINDOW", on_close)

    # ================= NAVBAR =================
    navbar = ctk.CTkFrame(booking_window, height=80, fg_color="white")
    navbar.pack(fill="x")

    ctk.CTkButton(
        navbar, text="< Back", command=on_close,
        fg_color="transparent", text_color="#0b3c8c"
    ).pack(side="left", padx=20)

    ctk.CTkLabel(
        navbar, text="✈ SKYVORA",
        font=("Arial", 30, "bold"),
        text_color="#0b3c8c"
    ).pack(side="left", padx=30)

    ctk.CTkButton(
        navbar, text="Home",
        fg_color="transparent",
        text_color="#0b3c8c",
        command=go_home
    ).pack(side="left")

    # ================= BODY =================
    body = ctk.CTkFrame(booking_window, fg_color="#eef2f7")
    body.pack(fill="both", expand=True, padx=16, pady=16)

    card = ctk.CTkFrame(body, fg_color="white", corner_radius=20)
    card.pack(fill="both", expand=True)

    ctk.CTkLabel(
        card,
        text="My Booking",
        font=("Arial", 40, "bold"),
        text_color="#0b3c8c"
    ).pack(anchor="w", padx=30, pady=20)

    # ================= SCROLL =================
    table_scroll = ctk.CTkScrollableFrame(card)
    table_scroll.pack(fill="both", expand=True, padx=20, pady=10)

    state = {"rows": [], "page": 0, "page_size": 20}

    # ================= STATUS =================
    def status_style(status):
        s = (status or "").lower()

        if s == "cancelled":
            return ("Cancelled", "#fce7e7", "#ef4444")

        return ("Booked", "#dbeafe", "#1d84df")

    # ================= DATE =================
    def format_date(val):
        if not val:
            return "--"
        return str(val)[:16]

    # ================= LOAD DATA =================
    def load_rows():
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, user_email, flight_no, from_city, to_city,
                   travel_date, amount, status
            FROM bookings
            WHERE user_email=?
            ORDER BY id DESC
        """, (session.CURRENT_USER_EMAIL,))

        state["rows"] = cur.fetchall() or []
        conn.close()

    # ================= CANCEL BOOKING =================
    def cancel_booking(booking_id):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE bookings
            SET status='CANCELLED'
            WHERE id=?
        """, (booking_id,))

        conn.commit()
        conn.close()

        load_rows()
        refresh()

    # ================= REFRESH UI =================
    def refresh():

        for w in table_scroll.winfo_children():
            w.destroy()

        rows = state["rows"]

        if not rows:
            ctk.CTkLabel(
                table_scroll,
                text="No bookings found.",
                font=("Arial", 18),
                text_color="#64748b"
            ).pack(pady=30)
            return

        for i, row in enumerate(rows, start=1):

            booking_id, email, flight_no, frm, to, date, amount, status = row

            status_text, bg, fg = status_style(status)

            row_frame = ctk.CTkFrame(table_scroll, fg_color="transparent")
            row_frame.pack(fill="x", pady=4)

            ctk.CTkLabel(row_frame, text=str(i), width=60).grid(row=0, column=0)
            ctk.CTkLabel(row_frame, text=booking_id, width=100).grid(row=0, column=1)
            ctk.CTkLabel(row_frame, text=flight_no, width=120).grid(row=0, column=2)
            ctk.CTkLabel(row_frame, text=format_date(date), width=160).grid(row=0, column=3)
            ctk.CTkLabel(row_frame, text=frm, width=120).grid(row=0, column=4)
            ctk.CTkLabel(row_frame, text=to, width=120).grid(row=0, column=5)
            ctk.CTkLabel(row_frame, text=f"Rs {amount}", width=100).grid(row=0, column=6)

            ctk.CTkLabel(
                row_frame,
                text=status_text,
                width=120,
                fg_color=bg,
                text_color=fg,
                corner_radius=10
            ).grid(row=0, column=7)

            action = ctk.CTkFrame(row_frame, fg_color="transparent")
            action.grid(row=0, column=8)

            def make_cancel(bid=booking_id):
                return lambda: cancel_booking(bid)

            if status != "CANCELLED":
                ctk.CTkButton(
                    action,
                    text="Cancel",
                    fg_color="red",
                    command=make_cancel()
                ).pack(side="left")

    # ================= INIT =================
    load_rows()
    refresh()

    return booking_window