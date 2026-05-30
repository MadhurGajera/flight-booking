import customtkinter as ctk
from tkinter import messagebox
import urllib.parse
import random
import os
import smtplib
import hashlib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from PIL import Image, ImageDraw, ImageFont

try:
    import qrcode
except:
    qrcode = None

import session
from booking_complete import open_booking_complete

try:
    from db import cursor, conn
except:
    cursor = None
    conn = None


def open_payment_page(parent, payment_data, profile=None):

    if not session.CURRENT_USER_EMAIL:
        messagebox.showerror("Login Required", "Please login first.")
        return

    payment_window = ctk.CTkToplevel(parent)
    payment_window.title("SKYVORA - Secure Payment")
    payment_window.geometry("1400x850")
    payment_window.state("zoomed")
    payment_window.configure(fg_color="#eef4ff")

    if profile is None:
        profile = {}

    # ================= USER =================

    profile_name = profile.get("name", "Guest User")

    profile_badge = profile.get(
        "badge_text",
        "".join([x[0] for x in profile_name.split()[:2]]).upper()
    )

    badge_color = profile.get(
        "badge_color",
        random.choice(
            ["#2563eb", "#7c3aed", "#0f766e", "#ea580c", "#dc2626"]
        ),
    )

    # ================= DATA =================

    booking_id = payment_data.get("booking_id", "NA")
    airline = payment_data.get("airline", "SKYVORA")

    departure = payment_data.get("departure", "--")
    arrival = payment_data.get("arrival", "--")

    trip_type = payment_data.get("trip_type", "One Way")

    amount = round(float(payment_data.get("amount", 0)), 2)
    subtotal = float(payment_data.get("subtotal", amount))
    discount = float(payment_data.get("discount", 0))
    taxes = float(payment_data.get("taxes", 0))

    final_amount = subtotal - discount + taxes
    amount = round(final_amount, 2)

    passengers = payment_data.get("passengers", [])

    email = (
        payment_data.get("email")
        or profile.get("email")
        or session.CURRENT_USER_EMAIL
    )

    return_departure = payment_data.get("return_departure", "--")
    return_arrival = payment_data.get("return_arrival", "--")
    return_airline = payment_data.get("return_airline", "--")

    is_round_trip = trip_type == "Round Trip"

    # ================= UPI =================

    upi_params = {
        "pa": "gajerajagrut07@okaxis",
        "pn": "Jagrut Gajera",
        "am": str(final_amount),
        "cu": "INR",
        "tn": f"SKYVORA Flight Booking {booking_id}",
    }

    upi_link = "upi://pay?" + urllib.parse.urlencode(upi_params)

    qr_image = None

    if qrcode is not None:

        qr = qrcode.QRCode(
            version=1,
            box_size=10,
            border=3,
        )

        qr.add_data(upi_link)
        qr.make(fit=True)

        qr_img = qr.make_image(
            fill_color="black",
            back_color="white"
        ).convert("RGB")

        qr_image = ctk.CTkImage(
            light_image=qr_img,
            size=(320, 320)
        )

        payment_window.qr_image = qr_image

    # ================= FUNCTIONS =================

    def close_page():

        payment_window.destroy()

        if parent is not None and parent.winfo_exists():
            parent.deiconify()

    def go_home():

        root = payment_window._root()

        payment_window.destroy()

        if parent is not None and parent.winfo_exists():
            parent.destroy()

        if root is not None and root.winfo_exists():
            root.deiconify()

    payment_window.protocol(
        "WM_DELETE_WINDOW",
        close_page
    )

    # ================= EMAIL =================

    def send_receipt(pdf_path):

        sender_email = "skyvora.noreply@gmail.com"
        sender_password = "agipweixuwwielhq"

        try:

            msg = MIMEMultipart()

            msg["From"] = sender_email
            msg["To"] = email
            msg["Subject"] = f"SKYVORA Ticket - {booking_id}"

            body = f"""
Hello,

Your booking is confirmed.

Booking ID : {booking_id}
Airline : {airline}
Amount Paid : Rs {amount}

Thank you for booking with SKYVORA.
"""

            msg.attach(MIMEText(body, "plain"))

            with open(pdf_path, "rb") as file:

                part = MIMEBase("application", "octet-stream")
                part.set_payload(file.read())

            encoders.encode_base64(part)

            part.add_header(
                "Content-Disposition",
                f'attachment; filename="{os.path.basename(pdf_path)}"'
            )

            msg.attach(part)

            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()

            server.login(sender_email, sender_password)

            server.sendmail(
                sender_email,
                email,
                msg.as_string()
            )

            server.quit()

            return True

        except Exception as e:
            print(e)
            return False

    # ================= PDF =================

    def generate_ticket_pdf():

        folder = os.path.join(
            os.path.dirname(__file__),
            "receipts"
        )

        os.makedirs(folder, exist_ok=True)

        pdf_path = os.path.join(
            folder,
            f"{booking_id}.pdf"
        )

        img = Image.new(
            "RGB",
            (1400, 1800),
            "#f5f7fb"
        )

        draw = ImageDraw.Draw(img)

        def font(size, bold=False):

            try:

                if bold:
                    return ImageFont.truetype(
                        "arialbd.ttf",
                        size
                    )

                return ImageFont.truetype(
                    "arial.ttf",
                    size
                )

            except:
                return ImageFont.load_default()

        # ================= HEADER =================

        draw.rounded_rectangle(
            (40, 40, 1360, 240),
            radius=25,
            fill="#123a8d"
        )

        draw.text(
            (80, 80),
            "✈ SKYVORA",
            fill="white",
            font=font(48, True)
        )

        draw.text(
            (80, 145),
            "E-Ticket Receipt",
            fill="white",
            font=font(30)
        )

        draw.text(
            (980, 90),
            f"Booking ID : {booking_id}",
            fill="white",
            font=font(24, True)
        )

        draw.text(
            (980, 135),
            datetime.now().strftime("%d %b %Y"),
            fill="white",
            font=font(22)
        )

        # ================= FLIGHT =================

        draw.rounded_rectangle(
            (50, 290, 1350, 620),
            radius=20,
            fill="white"
        )

        draw.text(
            (90, 330),
            f"{departure} ➜ {arrival}",
            fill="#111827",
            font=font(38, True)
        )

        draw.text(
            (90, 400),
            f"Airline : {airline}",
            fill="#374151",
            font=font(26)
        )

        draw.text(
            (90, 450),
            f"Trip Type : {trip_type}",
            fill="#374151",
            font=font(26)
        )

        if is_round_trip:

            draw.text(
                (90, 500),
                f"Return : {return_departure} ➜ {return_arrival}",
                fill="#374151",
                font=font(26)
            )

        # ================= PASSENGERS =================

        y = 700

        draw.text(
            (70, y),
            "Passenger Details",
            fill="#123a8d",
            font=font(34, True)
        )

        y += 80

        for i, p in enumerate(passengers, start=1):

            draw.rounded_rectangle(
                (60, y, 1340, y + 120),
                radius=18,
                fill="white"
            )

            name = f"{p.get('title', '')} {p.get('first_name', '')} {p.get('last_name', '')}"

            draw.text(
                (90, y + 25),
                name,
                fill="#111827",
                font=font(24, True)
            )

            draw.text(
                (90, y + 65),
                f"Seat : {p.get('seat_number', '--')}",
                fill="#16a34a",
                font=font(22)
            )

            draw.text(
                (450, y + 65),
                f"Passport : {p.get('passport_number', '--')}",
                fill="#374151",
                font=font(22)
            )

            y += 150

        # ================= PAYMENT =================

        draw.rounded_rectangle(
            (60, 1450, 1340, 1670),
            radius=20,
            fill="white"
        )

        draw.text(
            (90, 1490),
            "Payment Summary",
            fill="#123a8d",
            font=font(32, True)
        )

        draw.text(
            (100, 1560),
            f"Total Paid : Rs {amount}",
            fill="#dc2626",
            font=font(30, True)
        )

        draw.text(
            (1000, 1560),
            "Status : CONFIRMED",
            fill="#16a34a",
            font=font(26, True)
        )

        img.save(
            pdf_path,
            "PDF",
            resolution=100.0
        )

        return pdf_path

    # ================= PAYMENT SUCCESS =================

    def payment_success():

        try:

            pdf_path = generate_ticket_pdf()

            send_receipt(pdf_path)

        except Exception as e:
            print(e)
            pdf_path = None

        # ================= DATABASE =================

        try:
            import sqlite3
            db_conn = sqlite3.connect("travel_plan.db")
            db_cur = db_conn.cursor()
            db_cur.execute("""
            CREATE TABLE IF NOT EXISTS bookings(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_id TEXT,
                user_email TEXT,
                flight_no TEXT,
                from_city TEXT,
                to_city TEXT,
                travel_date TEXT,
                amount REAL,
                status TEXT DEFAULT 'BOOKED'
            )
            """)
            db_cur.execute("""
            INSERT INTO bookings
            (booking_id,user_email,flight_no,from_city,to_city,travel_date,amount,status)
            VALUES (?,?,?,?,?,?,?,?)
            """,(
                booking_id,
                email,
                airline,
                departure,
                arrival,
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                amount,
                'BOOKED'
            ))
            db_conn.commit()
            db_conn.close()

            if cursor is not None and conn is not None:

                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS booking_orders(
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        booking_id VARCHAR(50),
                        user_email VARCHAR(255),
                        airline VARCHAR(255),
                        departure VARCHAR(255),
                        arrival VARCHAR(255),
                        amount DECIMAL(10,2),
                        status VARCHAR(50),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )

                cursor.execute(
                    """
                    INSERT INTO booking_orders(
                        booking_id,
                        user_email,
                        airline,
                        departure,
                        arrival,
                        amount,
                        status
                    )
                    VALUES(%s,%s,%s,%s,%s,%s,%s)
                    """,
                    (
                        booking_id,
                        email,
                        airline,
                        departure,
                        arrival,
                        amount,
                        "Confirmed"
                    )
                )

                conn.commit()

        except Exception as e:
            print(e)

        open_booking_complete(
            payment_window,
            {
                "booking_id": booking_id,
                "airline": airline,
                "departure": departure,
                "arrival": arrival,
                "amount": amount,
                "email": email,
                "trip_type": trip_type,
                "receipt_pdf_path": pdf_path,
                "passengers": passengers,
            },
            {
                "name": profile_name,
                "badge_text": profile_badge,
                "badge_color": badge_color,
                "email": email,
            }
        )

        payment_window.withdraw()

    # ================= NAVBAR =================

    navbar = ctk.CTkFrame(
        payment_window,
        height=80,
        fg_color="white"
    )

    navbar.pack(fill="x")
    navbar.pack_propagate(False)

    ctk.CTkButton(
        navbar,
        text="← Back",
        width=100,
        fg_color="transparent",
        text_color="#123a8d",
        command=close_page
    ).pack(side="left", padx=20)

    logo = ctk.CTkLabel(
        navbar,
        text="✈ SKYVORA",
        font=("Arial", 32, "bold"),
        text_color="#123a8d",
        cursor="hand2"
    )

    logo.pack(side="left", padx=20)

    logo.bind(
        "<Button-1>",
        lambda e: go_home()
    )

    ctk.CTkButton(
        navbar,
        text="Home",
        fg_color="transparent",
        text_color="#123a8d",
        command=go_home
    ).pack(side="left", padx=10)

    # PROFILE

    profile_frame = ctk.CTkFrame(
        navbar,
        fg_color="transparent"
    )

    profile_frame.pack(
        side="right",
        padx=30
    )

    ctk.CTkLabel(
        profile_frame,
        text=profile_name,
        font=("Arial", 16, "bold"),
        text_color="#123a8d"
    ).pack(side="left", padx=10)

    ctk.CTkLabel(
        profile_frame,
        text=profile_badge,
        width=35,
        height=35,
        corner_radius=50,
        fg_color=badge_color,
        text_color="white",
        font=("Arial", 13, "bold")
    ).pack(side="left")

    # ================= BODY =================

    main = ctk.CTkFrame(
        payment_window,
        fg_color="#eef4ff"
    )

    main.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=20
    )

    left = ctk.CTkFrame(
        main,
        fg_color="white",
        corner_radius=20
    )

    left.pack(
        side="left",
        fill="both",
        expand=True,
        padx=(0, 15)
    )

    right = ctk.CTkFrame(
        main,
        width=420,
        fg_color="white",
        corner_radius=20
    )

    right.pack(
        side="right",
        fill="y"
    )

    right.pack_propagate(False)

    # ================= LEFT =================

    ctk.CTkLabel(
        left,
        text="Secure UPI Payment",
        font=("Arial", 36, "bold"),
        text_color="#123a8d"
    ).pack(pady=(35, 10))

    ctk.CTkLabel(
        left,
        text=f"Booking ID : {booking_id}",
        font=("Arial", 18),
        text_color="#475569"
    ).pack()

    if qr_image is not None:

        ctk.CTkLabel(
            left,
            text="",
            image=qr_image
        ).pack(pady=25)

    else:

        ctk.CTkLabel(
            left,
            text="Install qrcode library",
            text_color="red",
            font=("Arial", 18)
        ).pack(pady=20)

    ctk.CTkLabel(
        left,
        text=f"₹ {amount}",
        font=("Arial", 42, "bold"),
        text_color="#dc2626"
    ).pack()

    ctk.CTkLabel(
        left,
        text="Scan QR using any UPI app",
        font=("Arial", 18),
        text_color="#64748b"
    ).pack(pady=(10, 25))

    ctk.CTkButton(
        left,
        text="Verify Payment",
        width=260,
        height=55,
        font=("Arial", 18, "bold"),
        fg_color="#06b6d4",
        hover_color="#0891b2",
        command=payment_success
    ).pack()

    # ================= RIGHT =================

    ctk.CTkLabel(
        right,
        text="Booking Summary",
        font=("Arial", 30, "bold"),
        text_color="#123a8d"
    ).pack(anchor="w", padx=25, pady=(30, 20))

    summary = [
        ("Airline", airline),
        ("Departure", departure),
        ("Arrival", arrival),
        ("Trip Type", trip_type),
        ("Passengers", str(len(passengers))),
        ("Amount", f"₹ {final_amount}")
    ]

    if is_round_trip:

        summary.append(
            (
                "Return",
                f"{return_departure} ➜ {return_arrival}"
            )
        )

    for title, value in summary:

        box = ctk.CTkFrame(
            right,
            fg_color="#f8fbff",
            corner_radius=14,
            height=75
        )

        box.pack(
            fill="x",
            padx=20,
            pady=8
        )

        box.pack_propagate(False)

        ctk.CTkLabel(
            box,
            text=title,
            font=("Arial", 14, "bold"),
            text_color="#64748b"
        ).pack(anchor="w", padx=18, pady=(12, 0))

        ctk.CTkLabel(
            box,
            text=value,
            font=("Arial", 18, "bold"),
            text_color="#111827"
        ).pack(anchor="w", padx=18)

    ctk.CTkLabel(
        right,
        text="100% Secure Payment",
        font=("Arial", 16, "bold"),
        text_color="#16a34a"
    ).pack(pady=30)