import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import DateEntry
from PIL import Image
import session

try:
    from flight_search import open_flight_page
except Exception as e:
    print("Import Error:", e)
    open_flight_page = None

# ================= SETTINGS =================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ================= DASHBOARD WINDOW =================
dashboard = ctk.CTk()
dashboard.title("SKYVORA Dashboard")
dashboard.geometry("1700x950")
dashboard.configure(fg_color="#edf3f7")

# ================= FULLSCREEN =================
try:
    dashboard.state("zoomed")
except:
    pass

# ================= NAVBAR =================
navbar = ctk.CTkFrame(
    dashboard,
    fg_color="#02152d",
    height=90,
    corner_radius=0
)
navbar.pack(fill="x")
navbar.pack_propagate(False)

# ================= LOGO =================
ctk.CTkLabel(
    navbar,
    text="✈ SKYVORA",
    font=("Arial", 36, "bold"),
    text_color="#2f6bff"
).place(x=160, y=22)

# ================= USERNAME =================
if session.CURRENT_USER_EMAIL:
    username = session.CURRENT_USER_EMAIL.split("@")[0].title()
else:
    username = "Guest"

# ================= USER LABEL =================
ctk.CTkLabel(
    navbar,
    text=username,
    font=("Arial", 18, "bold"),
    text_color="white"
).place(relx=0.92, y=30, anchor="e")

# ================= MAIN FRAME =================
main = ctk.CTkScrollableFrame(
    dashboard,
    fg_color="#edf3f7"
)
main.pack(fill="both", expand=True)

# ================= TITLE =================
ctk.CTkLabel(
    main,
    text="Explore The World Together",
    font=("Arial", 42, "bold"),
    text_color="#1247a6"
).pack(pady=(20, 10))

# ================= SUBTITLE =================
ctk.CTkLabel(
    main,
    text="Find Awesome Flights And Packages",
    font=("Arial", 22),
    text_color="#1247a6"
).pack()

# ================= IMAGE =================
try:
    img = Image.open("01.jpg")

    plane = ctk.CTkImage(
        light_image=img,
        dark_image=img,
        size=(1450, 420)
    )

    ctk.CTkLabel(
        main,
        image=plane,
        text=""
    ).pack(pady=20)

except Exception as e:
    print("Image Error:", e)

# ================= SEARCH CARD =================
card = ctk.CTkFrame(
    main,
    fg_color="white",
    corner_radius=25,
    height=320
)
card.pack(fill="x", padx=25, pady=20)
card.pack_propagate(False)

# ================= TRIP TYPE =================
trip = ctk.StringVar(value="oneway")

trip_frame = ctk.CTkFrame(
    card,
    fg_color="transparent"
)
trip_frame.pack(anchor="w", padx=30, pady=(20, 10))

ctk.CTkRadioButton(
    trip_frame,
    text="One Way",
    variable=trip,
    value="oneway"
).pack(side="left", padx=10)

ctk.CTkRadioButton(
    trip_frame,
    text="Round Trip",
    variable=trip,
    value="roundtrip"
).pack(side="left", padx=10)

# ================= FORM =================
form = ctk.CTkFrame(
    card,
    fg_color="transparent"
)
form.pack(pady=15)

# ================= FROM =================
ctk.CTkLabel(
    form,
    text="From"
).grid(row=0, column=0, sticky="w", padx=10)

from_entry = ctk.CTkEntry(
    form,
    width=190,
    height=45,
    placeholder_text="Enter Airport Code"
)
from_entry.grid(row=1, column=0, padx=10)

# ================= TO =================
ctk.CTkLabel(
    form,
    text="To"
).grid(row=0, column=1, sticky="w", padx=10)

to_entry = ctk.CTkEntry(
    form,
    width=190,
    height=45,
    placeholder_text="Enter Airport Code"
)
to_entry.grid(row=1, column=1, padx=10)

# ================= DATE =================
ctk.CTkLabel(
    form,
    text="Journey Date"
).grid(row=0, column=2, sticky="w", padx=10)

journey_date = DateEntry(
    form,
    width=14
)
journey_date.grid(row=1, column=2, padx=10)

# ================= PASSENGERS =================
ctk.CTkLabel(
    form,
    text="Passenger"
).grid(row=0, column=3, sticky="w", padx=10)

passenger_menu = ctk.CTkOptionMenu(
    form,
    values=[
        "1 Passenger",
        "2 Passenger",
        "3 Passenger",
        "4 Passenger"
    ],
    width=170,
    height=45
)
passenger_menu.grid(row=1, column=3, padx=10)
passenger_menu.set("1 Passenger")

# ================= CLASS =================
ctk.CTkLabel(
    form,
    text="Class"
).grid(row=0, column=4, sticky="w", padx=10)

class_menu = ctk.CTkOptionMenu(
    form,
    values=[
        "Economy",
        "Business",
        "First Class"
    ],
    width=170,
    height=45
)
class_menu.grid(row=1, column=4, padx=10)
class_menu.set("Economy")

# ================= HELPER TEXT =================
ctk.CTkLabel(
    form,
    text="Use Airport Codes Like: DEL, BOM, DXB, RAJ",
    font=("Arial", 11),
    text_color="gray"
).grid(row=2, column=0, columnspan=5, pady=10)

# ================= SEARCH FUNCTION =================
def search_flights():

    departure = from_entry.get().strip().upper()
    arrival = to_entry.get().strip().upper()

    if not departure or not arrival:
        messagebox.showerror(
            "Error",
            "Please enter source and destination"
        )
        return

    search_data = {
        "from": departure,
        "to": arrival,
        "date": journey_date.get(),
        "passenger": passenger_menu.get(),
        "class": class_menu.get(),
        "trip_type": "Round Trip" if trip.get() == "roundtrip" else "One Way",
        "email": session.CURRENT_USER_EMAIL,
        "profile_name": username
    }

    try:

        if open_flight_page:

            dashboard.withdraw()

            flight_window = open_flight_page(
                dashboard,
                search_data
            )

            if flight_window is None:
                dashboard.deiconify()

        else:

            messagebox.showerror(
                "Error",
                "flight_search.py not found"
            )

    except Exception as e:

        dashboard.deiconify()

        messagebox.showerror(
            "Flight Search Error",
            str(e)
        )

# ================= SEARCH BUTTON =================
ctk.CTkButton(
    card,
    text="🔍 Search Flights",
    width=260,
    height=50,
    fg_color="#06b6d4",
    hover_color="#0891b2",
    font=("Arial", 18, "bold"),
    command=search_flights
).pack(pady=20)

# ================= START APP =================
dashboard.mainloop()