import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox

from passenger_detail import open_passenger_detail
import session


def open_seat_selection(parent, flight_data, profile=None):
    if not session.CURRENT_USER_EMAIL:
        messagebox.showerror("Login Required", "Please login first to continue.")
        return None

    seat_window = ctk.CTkToplevel(parent)
    seat_window.geometry("1220x880")
    seat_window.minsize(1080, 760)
    seat_window.title("SKYVORA - Seat Selection")
    seat_window.state("zoomed")
    seat_window.lift()
    seat_window.focus_force()

    if profile is None:
        profile = {}

    profile_name = profile.get("name", "Dishank Patel")
    profile_badge_text = profile.get("badge_text", "U")
    profile_badge_color = profile.get("badge_color", "#0b3c8c")
    profile_email = profile.get("email")

    try:
        passenger_count = max(1, min(4, int(profile.get("passenger_count", 1))))
    except (TypeError, ValueError):
        passenger_count = 1

    is_round_trip = str(flight_data.get("trip_type", "One Way")) == "Round Trip"
    return_flight = flight_data.get("return_flight", {}) if is_round_trip else {}
    onward_fare = float(flight_data.get("price", 0.0))
    return_fare = float(return_flight.get("price", 0.0)) if is_round_trip else 0.0
    total_fare = float(flight_data.get("total_price", onward_fare + return_fare))

    all_rows = list(range(1, 31))
    all_cols = ["A", "B", "C", "D", "E", "F"]
    all_seats = [f"{row}{col}" for row in all_rows for col in all_cols]

    def build_blocked_seats(seed_text):
        seed = sum(ord(ch) for ch in seed_text)
        blocked_count = max(18, len(all_seats) // 6)
        blocked = set()
        for offset in range(len(all_seats)):
            idx = (seed + offset * 11) % len(all_seats)
            blocked.add(all_seats[idx])
            if len(blocked) >= blocked_count:
                break
        return blocked

    onward_seed = f"{flight_data.get('airline', '')}|{flight_data.get('dep', '')}|{flight_data.get('arr', '')}|onward"
    return_seed = f"{return_flight.get('airline', '')}|{return_flight.get('dep', '')}|{return_flight.get('arr', '')}|return"

    blocked_onward = build_blocked_seats(onward_seed)
    blocked_return = build_blocked_seats(return_seed) if is_round_trip else set()

    selected_onward = set(profile.get("selected_seats", []))
    selected_onward = {seat for seat in selected_onward if seat in all_seats and seat not in blocked_onward}

    selected_return = set(profile.get("selected_return_seats", []))
    selected_return = {seat for seat in selected_return if seat in all_seats and seat not in blocked_return}

    active_leg = ctk.StringVar(value="Onward")
    zoom_var = ctk.DoubleVar(value=1.0)

    seat_buttons = {}

    def seat_sort_key(seat_code):
        row_part = "".join(ch for ch in seat_code if ch.isdigit())
        col_part = "".join(ch for ch in seat_code if ch.isalpha())
        return (int(row_part) if row_part else 0, col_part)

    def go_home():
        root = seat_window._root()
        seat_window.destroy()
        if parent is not None and parent.winfo_exists():
            parent.destroy()
        if root is not None and root.winfo_exists():
            root.deiconify()
            root.lift()
            root.focus_force()

    def on_close():
        seat_window.destroy()
        if parent is not None and parent.winfo_exists():
            parent.deiconify()
            parent.lift()
            parent.focus_force()

    seat_window.protocol("WM_DELETE_WINDOW", on_close)

    navbar = ctk.CTkFrame(seat_window, height=80, fg_color="white")
    navbar.pack(fill="x")
    navbar.pack_propagate(False)

    ctk.CTkButton(
        navbar,
        text="< Back",
        width=90,
        fg_color="transparent",
        text_color="#0b3c8c",
        command=on_close,
    ).pack(side="left", padx=(20, 8))

    ctk.CTkLabel(
        navbar,
        text="✈ SKYVORA",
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
    ).pack(side="left", padx=12)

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

    body = ctk.CTkFrame(seat_window, fg_color="#eef2f7")
    body.pack(fill="both", expand=True, padx=18, pady=18)

    left_panel = ctk.CTkFrame(body, corner_radius=16, fg_color="white")
    left_panel.pack(side="left", fill="both", expand=True, padx=(0, 12))

    right_panel = ctk.CTkFrame(body, width=320, corner_radius=16, fg_color="white")
    right_panel.pack(side="right", fill="y")
    right_panel.pack_propagate(False)

    ctk.CTkLabel(
        left_panel,
        text="Seat Selection",
        font=("Arial", 28, "bold"),
        text_color="#123a8d",
    ).pack(anchor="w", padx=24, pady=(18, 4))

    leg_info_label = ctk.CTkLabel(
        left_panel,
        text="",
        font=("Arial", 14),
        text_color="#5e6d89",
    )
    leg_info_label.pack(anchor="w", padx=24, pady=(0, 8))

    controls = ctk.CTkFrame(left_panel, fg_color="transparent")
    controls.pack(fill="x", padx=24, pady=(0, 10))

    if is_round_trip:
        ctk.CTkSegmentedButton(
            controls,
            values=["Onward", "Return"],
            variable=active_leg,
            command=lambda _value: refresh_seat_ui(),
        ).pack(side="left")

    zoom_bar = ctk.CTkFrame(controls, fg_color="transparent")
    zoom_bar.pack(side="right")

    ctk.CTkLabel(zoom_bar, text="Zoom", font=("Arial", 12, "bold"), text_color="#123a8d").pack(side="left", padx=(0, 6))

    def apply_zoom(level):
        level = max(0.8, min(1.6, round(float(level), 2)))
        zoom_var.set(level)
        render_plane_layout()
        refresh_seat_ui()

    ctk.CTkButton(zoom_bar, text="-", width=30, command=lambda: apply_zoom(zoom_var.get() - 0.1)).pack(side="left")
    zoom_slider = ctk.CTkSlider(zoom_bar, from_=0.8, to=1.6, number_of_steps=8, variable=zoom_var, command=apply_zoom)
    zoom_slider.pack(side="left", padx=6)
    ctk.CTkButton(zoom_bar, text="+", width=30, command=lambda: apply_zoom(zoom_var.get() + 0.1)).pack(side="left")

    legend = ctk.CTkFrame(left_panel, fg_color="transparent")
    legend.pack(anchor="w", padx=24, pady=(0, 10))

    for color, text in [
        ("#b0b6bf", "Empty"),
        ("#2bbf6a", "Selected"),
        ("#485366", "Occupied"),
    ]:
        ctk.CTkLabel(
            legend,
            text="  ",
            width=22,
            height=16,
            corner_radius=8,
            fg_color=color,
        ).pack(side="left", padx=(0, 4))
        ctk.CTkLabel(legend, text=text, font=("Arial", 13), text_color="#5e6d89").pack(side="left", padx=(0, 14))

    seat_status_label = ctk.CTkLabel(
        left_panel,
        text="",
        font=("Arial", 14, "bold"),
        text_color="#123a8d",
    )
    seat_status_label.pack(anchor="w", padx=24, pady=(0, 8))

    seat_canvas_wrap = ctk.CTkScrollableFrame(left_panel, fg_color="#f8fafc", corner_radius=14)
    seat_canvas_wrap.pack(fill="both", expand=True, padx=22, pady=(0, 18))

    canvas = tk.Canvas(seat_canvas_wrap, bg="#f8fafc", highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    onward_selected_label = ctk.CTkLabel(right_panel, text="", font=("Arial", 13), text_color="#5e6d89")
    return_selected_label = ctk.CTkLabel(right_panel, text="", font=("Arial", 13), text_color="#5e6d89")

    def get_leg_config():
        if active_leg.get() == "Return" and is_round_trip:
            return {
                "name": "Return",
                "flight": return_flight,
                "blocked": blocked_return,
                "selected": selected_return,
            }
        return {
            "name": "Onward",
            "flight": flight_data,
            "blocked": blocked_onward,
            "selected": selected_onward,
        }

    def seat_color(seat_code):
        cfg = get_leg_config()
        if seat_code in cfg["blocked"]:
            return "#485366"
        if seat_code in cfg["selected"]:
            return "#2bbf6a"
        return "#ffffff"

    def refresh_summary_labels():
        onward_sorted = sorted(selected_onward, key=seat_sort_key)
        onward_selected_label.configure(text=f"Onward Seats: {', '.join(onward_sorted) if onward_sorted else 'None'}")
        if is_round_trip:
            return_sorted = sorted(selected_return, key=seat_sort_key)
            return_selected_label.configure(text=f"Return Seats: {', '.join(return_sorted) if return_sorted else 'None'}")

    def refresh_seat_ui():
        cfg = get_leg_config()
        leg_flight = cfg["flight"]
        leg_info_label.configure(
            text=(
                f"{cfg['name']}: {leg_flight.get('airline', 'Flight')}  |  "
                f"{leg_flight.get('dep', '--')} -> {leg_flight.get('arr', '--')}"
            )
        )

        sorted_selected = sorted(cfg["selected"], key=seat_sort_key)
        seat_status_label.configure(
            text=(
                f"{cfg['name']} Selected {len(sorted_selected)} / {passenger_count}: "
                f"{', '.join(sorted_selected) if sorted_selected else 'None'}"
            )
        )

        for seat_code, button in seat_buttons.items():
            is_blocked = seat_code in cfg["blocked"]
            button.configure(
                fg_color=seat_color(seat_code),
                text_color="#2d5f70" if not is_blocked else "white",
                border_color="#4f7f93" if not is_blocked else "#485366",
                border_width=1,
                state="disabled" if is_blocked else "normal",
            )

        refresh_summary_labels()

    def toggle_seat(seat_code):
        cfg = get_leg_config()
        blocked = cfg["blocked"]
        selected = cfg["selected"]

        if seat_code in blocked:
            return
        if seat_code in selected:
            selected.remove(seat_code)
        else:
            if len(selected) >= passenger_count:
                messagebox.showwarning(
                    "Seat Limit",
                    f"You can select only {passenger_count} seat(s) for this {cfg['name'].lower()} flight.",
                )
                return
            selected.add(seat_code)

        refresh_seat_ui()

    def render_plane_layout():
        for button in seat_buttons.values():
            button.destroy()
        seat_buttons.clear()
        canvas.delete("all")

        scale = float(zoom_var.get())

        c_w = int(900 * scale)
        c_h = int(2100 * scale)
        canvas.configure(width=c_w, height=c_h, scrollregion=(0, 0, c_w, c_h))

        center_x = c_w // 2
        fuselage_w = int(260 * scale)
        left_x = center_x - fuselage_w // 2
        right_x = center_x + fuselage_w // 2

        wing_y = int(980 * scale)
        wing_span = int(420 * scale)
        wing_depth = int(220 * scale)

        canvas.create_polygon(
            left_x, wing_y,
            left_x - wing_span, wing_y + wing_depth,
            left_x - wing_span + int(30 * scale), wing_y + wing_depth + int(70 * scale),
            left_x, wing_y + int(50 * scale),
            fill="#b7cfdb", outline=""
        )
        canvas.create_polygon(
            right_x, wing_y,
            right_x + wing_span, wing_y + wing_depth,
            right_x + wing_span - int(30 * scale), wing_y + wing_depth + int(70 * scale),
            right_x, wing_y + int(50 * scale),
            fill="#b7cfdb", outline=""
        )

        tail_y = int(1880 * scale)
        canvas.create_polygon(
            center_x - int(120 * scale), tail_y,
            center_x - int(260 * scale), tail_y + int(140 * scale),
            center_x - int(130 * scale), tail_y + int(115 * scale),
            center_x, tail_y + int(300 * scale),
            fill="#d9d9d9", outline=""
        )
        canvas.create_polygon(
            center_x + int(120 * scale), tail_y,
            center_x + int(260 * scale), tail_y + int(140 * scale),
            center_x + int(130 * scale), tail_y + int(115 * scale),
            center_x, tail_y + int(300 * scale),
            fill="#d9d9d9", outline=""
        )

        body_top = int(120 * scale)
        body_bottom = int(1940 * scale)

        canvas.create_oval(left_x, int(10 * scale), right_x, int(240 * scale), fill="#f9f9f9", outline="#cfd7df", width=2)
        canvas.create_rectangle(left_x, body_top, right_x, body_bottom, fill="#f9f9f9", outline="#cfd7df", width=2)
        canvas.create_oval(left_x, body_bottom - int(80 * scale), right_x, body_bottom + int(140 * scale), fill="#f9f9f9", outline="#cfd7df", width=2)

        canvas.create_polygon(
            center_x - int(58 * scale), int(70 * scale),
            center_x - int(26 * scale), int(34 * scale),
            center_x + int(26 * scale), int(34 * scale),
            center_x + int(58 * scale), int(70 * scale),
            center_x + int(40 * scale), int(108 * scale),
            center_x - int(40 * scale), int(108 * scale),
            fill="#b8d8ea", outline=""
        )

        canvas.create_line(
            left_x + int(12 * scale),
            int(300 * scale),
            right_x - int(12 * scale),
            int(300 * scale),
            fill="#c5d0da",
            width=max(1, int(2 * scale)),
        )
        canvas.create_line(
            left_x + int(12 * scale),
            int(560 * scale),
            right_x - int(12 * scale),
            int(560 * scale),
            fill="#c5d0da",
            width=max(1, int(2 * scale)),
        )

        col_offsets = {
            "A": -int(72 * scale),
            "B": -int(46 * scale),
            "C": -int(20 * scale),
            "D": int(20 * scale),
            "E": int(46 * scale),
            "F": int(72 * scale),
        }

        start_y = int(330 * scale)
        row_step = int(50 * scale)

        for row_no in all_rows:
            y = start_y + (row_no - 1) * row_step

            canvas.create_text(left_x - int(18 * scale), y, text=str(row_no), fill="#8596a8", font=("Arial", max(8, int(10 * scale)), "bold"))
            canvas.create_text(right_x + int(18 * scale), y, text=str(row_no), fill="#8596a8", font=("Arial", max(8, int(10 * scale)), "bold"))

            for col in all_cols:
                code = f"{row_no}{col}"
                x = center_x + col_offsets[col]

                btn = ctk.CTkButton(
                    seat_canvas_wrap,
                    text=code,
                    width=max(28, int(28 * scale)),
                    height=max(22, int(22 * scale)),
                    corner_radius=max(5, int(6 * scale)),
                    fg_color=seat_color(code),
                    hover_color="#a9d5f2",
                    text_color="#2d5f70",
                    border_color="#4f7f93",
                    border_width=1,
                    font=("Arial", max(7, int(8 * scale)), "bold"),
                    command=lambda seat=code: toggle_seat(seat),
                )

                canvas.create_window(x, y, window=btn)
                seat_buttons[code] = btn

        refresh_seat_ui()

    ctk.CTkLabel(
        right_panel,
        text="Trip Summary",
        font=("Arial", 24, "bold"),
        text_color="#123a8d",
    ).pack(anchor="w", padx=20, pady=(22, 14))

    ctk.CTkLabel(
        right_panel,
        text=f"Passengers: {passenger_count}",
        font=("Arial", 14, "bold"),
        text_color="#123a8d",
    ).pack(anchor="w", padx=20, pady=4)

    ctk.CTkLabel(
        right_panel,
        text=f"Onward: {flight_data.get('dep', '--')} -> {flight_data.get('arr', '--')}",
        font=("Arial", 14),
        text_color="#5e6d89",
    ).pack(anchor="w", padx=20, pady=2)

    if is_round_trip:
        ctk.CTkLabel(
            right_panel,
            text=f"Return: {return_flight.get('dep', '--')} -> {return_flight.get('arr', '--')}",
            font=("Arial", 14),
            text_color="#5e6d89",
        ).pack(anchor="w", padx=20, pady=2)

    ctk.CTkLabel(
        right_panel,
        text=f"Total Fare: Rs {total_fare * passenger_count:,.2f}",
        font=("Arial", 15, "bold"),
        text_color="#0b3c8c",
    ).pack(anchor="w", padx=20, pady=(8, 14))

    onward_selected_label.pack(anchor="w", padx=20, pady=2)
    if is_round_trip:
        return_selected_label.pack(anchor="w", padx=20, pady=(0, 10))

    def continue_to_passenger_details():
        if len(selected_onward) != passenger_count:
            messagebox.showwarning(
                "Select Seats",
                f"Please select {passenger_count} onward seat(s) to continue.",
            )
            return

        if is_round_trip and len(selected_return) != passenger_count:
            messagebox.showwarning(
                "Select Seats",
                f"Please select {passenger_count} return seat(s) to continue.",
            )
            return

        open_passenger_detail(
            seat_window,
            flight_data,
            {
                "email": profile_email,
                "passenger_count": passenger_count,
                "name": profile_name,
                "badge_text": profile_badge_text,
                "badge_color": profile_badge_color,
                "selected_seats": sorted(selected_onward, key=seat_sort_key),
                "selected_return_seats": sorted(selected_return, key=seat_sort_key) if is_round_trip else [],
                "trip_type": "Round Trip" if is_round_trip else "One Way",
                "return_flight": return_flight if is_round_trip else {},
                "total_price": total_fare,
            },
        )
        seat_window.withdraw()

    ctk.CTkButton(
        right_panel,
        text="Continue",
        fg_color="#16b6c9",
        hover_color="#1395a4",
        width=250,
        height=42,
        command=continue_to_passenger_details,
    ).pack(side="bottom", padx=20, pady=20)

    render_plane_layout()
    return seat_window
