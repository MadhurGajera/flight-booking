import customtkinter as ctk
import bcrypt
import json
import os

from tkinter import messagebox
from datetime import datetime

import session

# ================= APP SETTINGS =================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ================= APP WINDOW =================
app = ctk.CTk()
app.title("SKYVORA - Login System")
app.geometry("1200x700")
app.configure(fg_color="#f8fafc")

# ================= FULL SCREEN =================
def maximize_window(window):

    try:
        window.state("zoomed")
    except:
        pass

    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()

    window.geometry(f"{screen_width}x{screen_height}+0+0")

maximize_window(app)

# ================= CREATE JSON FILE =================
if not os.path.exists("users.json"):

    with open("users.json", "w") as file:
        json.dump([], file)

# ================= GLOBAL MODE =================
mode = "login"

# ================= MAIN CARD =================
main_card = ctk.CTkFrame(
    app,
    width=1000,
    height=600,
    fg_color="white",
    corner_radius=20
)

main_card.place(relx=0.5, rely=0.5, anchor="center")

# ================= LEFT PANEL =================
left_panel = ctk.CTkFrame(
    main_card,
    width=500,
    height=600,
    fg_color="#0ea5e9",
    corner_radius=20
)

left_panel.place(x=0, y=0)

# ================= LOGO =================
ctk.CTkLabel(
    left_panel,
    text="✈ SKYVORA",
    font=("Arial", 50, "bold"),
    text_color="white"
).place(x=70, y=100)

# ================= TITLE =================
ctk.CTkLabel(
    left_panel,
    text="Get Better Travel\nExperience With Us!",
    font=("Arial", 30, "bold"),
    text_color="white",
    justify="center"
).place(x=80, y=230)

# ================= FEATURES =================
features = [
    "🌍 Global Travel Access",
    "🎫 Easy Booking System",
    "💰 Best Price Guarantee",
    "🔒 Secure Transactions"
]

y = 370

for feature in features:

    ctk.CTkLabel(
        left_panel,
        text=feature,
        font=("Arial", 16),
        text_color="white"
    ).place(x=80, y=y)

    y += 45

# ================= RIGHT PANEL =================
right_panel = ctk.CTkFrame(
    main_card,
    width=500,
    height=600,
    fg_color="white",
    corner_radius=20
)

right_panel.place(x=500, y=0)

# ================= HEADING =================
heading = ctk.CTkLabel(
    right_panel,
    text="Welcome Back 👋",
    font=("Arial", 30, "bold"),
    text_color="#0ea5e9"
)

heading.place(x=120, y=90)

# ================= SUBTITLE =================
subtitle = ctk.CTkLabel(
    right_panel,
    text="Login to continue your journey",
    font=("Arial", 14),
    text_color="#64748b"
)

subtitle.place(x=135, y=140)

# ================= EMAIL LABEL =================
ctk.CTkLabel(
    right_panel,
    text="Email",
    font=("Arial", 13),
    text_color="#475569"
).place(x=75, y=200)

# ================= EMAIL ENTRY =================
email_entry = ctk.CTkEntry(
    right_panel,
    width=350,
    height=45,
    placeholder_text="Enter your email"
)

email_entry.place(x=75, y=225)

# ================= PASSWORD LABEL =================
ctk.CTkLabel(
    right_panel,
    text="Password",
    font=("Arial", 13),
    text_color="#475569"
).place(x=75, y=290)

# ================= PASSWORD ENTRY =================
password_entry = ctk.CTkEntry(
    right_panel,
    width=350,
    height=45,
    placeholder_text="Enter your password",
    show="*"
)

password_entry.place(x=75, y=315)

# ================= SHOW PASSWORD =================
def toggle_password():

    if password_entry.cget("show") == "":
        password_entry.configure(show="*")
    else:
        password_entry.configure(show="")

show_password = ctk.CTkCheckBox(
    right_panel,
    text="Show Password",
    command=toggle_password
)

show_password.place(x=80, y=370)

# ================= ERROR LABEL =================
error_label = ctk.CTkLabel(
    right_panel,
    text="",
    font=("Arial", 12),
    text_color="red"
)

error_label.place(x=75, y=410)

# ================= OPEN DASHBOARD =================
def open_dashboard():

    try:

        app.destroy()

        import dashboard

    except Exception as e:

        messagebox.showerror(
            "Dashboard Error",
            str(e)
        )

# ================= LOGIN FUNCTION =================
def login():

    user_email = email_entry.get().strip()
    user_password = password_entry.get().strip()

    if user_email == "" or user_password == "":

        error_label.configure(
            text="Please fill all fields",
            text_color="red"
        )

        return

    try:

        with open("users.json", "r") as file:

            users = json.load(file)

        for user in users:

            if user["email"] == user_email:

                stored_hash = user["password"]

                if bcrypt.checkpw(
                    user_password.encode("utf-8"),
                    stored_hash.encode("utf-8")
                ):

                    session.CURRENT_USER_EMAIL = user_email

                    error_label.configure(
                        text="Login Successful!",
                        text_color="green"
                    )

                    app.after(1000, open_dashboard)

                    return

                else:

                    error_label.configure(
                        text="Incorrect Password",
                        text_color="red"
                    )

                    return

        error_label.configure(
            text="User does not exist",
            text_color="red"
        )

    except Exception as e:

        messagebox.showerror(
            "Login Error",
            str(e)
        )

# ================= REGISTER FUNCTION =================
def register():

    user_email = email_entry.get().strip()
    user_password = password_entry.get().strip()

    if user_email == "" or user_password == "":

        error_label.configure(
            text="Please fill all fields",
            text_color="red"
        )

        return

    try:

        with open("users.json", "r") as file:

            users = json.load(file)

        for user in users:

            if user["email"] == user_email:

                error_label.configure(
                    text="User already exists",
                    text_color="red"
                )

                return

        hashed_password = bcrypt.hashpw(
            user_password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        users.append({
            "email": user_email,
            "password": hashed_password,
            "created_at": str(datetime.now())
        })

        with open("users.json", "w") as file:

            json.dump(users, file, indent=4)

        error_label.configure(
            text="Account Created Successfully!",
            text_color="green"
        )

    except Exception as e:

        messagebox.showerror(
            "Register Error",
            str(e)
        )

# ================= MAIN ACTION =================
def main_action():

    global mode

    if mode == "login":
        login()
    else:
        register()

# ================= LOGIN BUTTON =================
action_button = ctk.CTkButton(
    right_panel,
    text="Login",
    width=350,
    height=45,
    fg_color="#0ea5e9",
    hover_color="#0284c7",
    font=("Arial", 15, "bold"),
    command=main_action
)

action_button.place(x=75, y=450)

# ================= SWITCH LABELS =================
switch_text = ctk.CTkLabel(
    right_panel,
    text="Don't have an account?",
    font=("Arial", 12),
    text_color="#64748b"
)

switch_text.place(x=115, y=520)

switch_link = ctk.CTkLabel(
    right_panel,
    text="Sign Up",
    font=("Arial", 12, "bold"),
    text_color="#0ea5e9",
    cursor="hand2"
)

switch_link.place(x=285, y=520)

# ================= SWITCH MODE =================
def switch_mode(event=None):

    global mode

    error_label.configure(text="")

    if mode == "login":

        mode = "register"

        heading.configure(text="Create Account ✨")

        subtitle.configure(
            text="Register to continue"
        )

        action_button.configure(text="Sign Up")

        switch_text.configure(
            text="Already have an account?"
        )

        switch_link.configure(text="Login")

    else:

        mode = "login"

        heading.configure(text="Welcome Back 👋")

        subtitle.configure(
            text="Login to continue your journey"
        )

        action_button.configure(text="Login")

        switch_text.configure(
            text="Don't have an account?"
        )

        switch_link.configure(text="Sign Up")

# ================= BIND SWITCH =================
switch_link.bind("<Button-1>", switch_mode)

# ================= FORGOT PASSWORD =================
ctk.CTkButton(
    right_panel,
    text="Forgot Password?",
    fg_color="transparent",
    text_color="#0ea5e9",
    hover=False
).place(x=295, y=370)

# ================= MAIN LOOP =================
app.mainloop()

