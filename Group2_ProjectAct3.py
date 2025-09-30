import requests
import urllib.parse
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import ttkbootstrap as tb

# ------------------------------
# GraphHopper API settings
# ------------------------------
route_url = "https://graphhopper.com/api/1/route?"
key = "78fdc97f-ca18-40ed-aeb2-b2e2e0b008ed"  # Replace with your API key

# ------------------------------
# Geocoding Function
# ------------------------------
def geocoding(location, key):
    if location.strip() == "":
        return None, None, None

    geocode_url = "https://graphhopper.com/api/1/geocode?"
    url = geocode_url + urllib.parse.urlencode({"q": location, "limit": "1", "key": key})

    response = requests.get(url)
    json_data = response.json()
    json_status = response.status_code

    if json_status == 200 and len(json_data.get("hits", [])) != 0:
        lat = json_data["hits"][0]["point"]["lat"]
        lng = json_data["hits"][0]["point"]["lng"]
        name = json_data["hits"][0]["name"]
        country = json_data["hits"][0].get("country", "")
        state = json_data["hits"][0].get("state", "")

        if state and country:
            new_loc = f"{name}, {state}, {country}"
        elif country:
            new_loc = f"{name}, {country}"
        else:
            new_loc = name

        return lat, lng, new_loc
    else:
        return None, None, location

# ------------------------------
# Routing Function
# ------------------------------
def get_route():
    start = entry_start.get()
    end = entry_end.get()
    vehicle = combo_vehicle.get().lower()
    unit = combo_units.get().lower()

    lat1, lng1, loc1 = geocoding(start, key)
    lat2, lng2, loc2 = geocoding(end, key)

    if not lat1 or not lat2:
        messagebox.showerror("Error", "Could not geocode one of the locations.")
        return

    op = "&point=" + str(lat1) + "%2C" + str(lng1)
    dp = "&point=" + str(lat2) + "%2C" + str(lng2)
    paths_url = route_url + urllib.parse.urlencode({"key": key, "vehicle": vehicle}) + op + dp

    response = requests.get(paths_url)
    paths_data = response.json()
    paths_status = response.status_code

    if paths_status != 200:
        messagebox.showerror("Error", f"Routing API failed: {paths_data.get('message', 'Unknown error')}")
        return

    # Extract route details
    distance_m = paths_data["paths"][0]["distance"]
    time_ms = paths_data["paths"][0]["time"]

    km = distance_m / 1000
    miles = km / 1.61
    sec = int(time_ms / 1000 % 60)
    minutes = int(time_ms / 1000 / 60 % 60)
    hr = int(time_ms / 1000 / 60 / 60)

    if unit == "km":
        distance_str = f"{km:.1f} km"
    else:
        distance_str = f"{miles:.1f} miles"

    # Vehicle icon
    icons = {"car": "🚗", "bike": "🚲", "foot": "🚶"}
    vehicle_icon = icons.get(vehicle, "❓")

    # Update Summary Labels
    lbl_from.config(text=loc1)
    lbl_to.config(text=loc2)
    lbl_mode.config(text=f"{vehicle_icon} {vehicle.title()}")
    lbl_distance.config(text=distance_str)
    lbl_duration.config(text=f"{hr:02d}:{minutes:02d}:{sec:02d}")

    if vehicle == "car":
        avg_fuel_eff = 12  # km per liter
        fuel_used = km / avg_fuel_eff
        est_cost = fuel_used * 70  # PHP per liter
        lbl_fuel.config(text=f"{fuel_used:.2f} L")
        lbl_cost.config(text=f"₱{est_cost:.2f}")
        fuel_frame.pack(fill="x", pady=(15, 0))
    else:
        fuel_frame.pack_forget()

    # Show summary and directions
    summary_frame.pack(fill="x", pady=(0, 15))
    directions_frame.pack(fill="both", expand=True)

    # ------------------------------
    # Directions with Icons and Colors
    # ------------------------------
    text_directions.delete(1.0, tk.END)
    
    step_num = 0
    for step in paths_data["paths"][0]["instructions"]:
        path = step["text"]
        step_km = step["distance"] / 1000
        sign = step.get("sign", None)

        if sign == 0:  # Continue
            icon, color = "⬆️", "#28a745"
        elif sign == -2:  # Left
            icon, color = "⬅️", "#dc3545"
        elif sign == -1:  # Slight left
            icon, color = "↙️", "#dc3545"
        elif sign == -3:  # Sharp left
            icon, color = "↖️", "#dc3545"
        elif sign == 2:  # Right
            icon, color = "➡️", "#007bff"
        elif sign == 1:  # Slight right
            icon, color = "↘️", "#007bff"
        elif sign == 3:  # Sharp right
            icon, color = "↗️", "#007bff"
        elif sign == 4:  # Destination reached
            icon, color = "🏁", "#6f42c1"
        elif sign == 6:  # Roundabout
            icon, color = "🔄", "#fd7e14"
        else:
            icon, color = "➡️", "#28a745"

        if unit == "km":
            distance_text = f"{step_km:.1f} km"
        else:
            distance_text = f"{step_km/1.61:.1f} miles"

        # Create step card format
        if sign != 4:  # Not destination
            step_num += 1
            step_text = f"  {icon}  {path}\n      {distance_text}\n\n"
        else:
            step_text = f"  {icon}  {path}\n\n"
        
        text_directions.insert(tk.END, step_text)

    # Configure text widget for better appearance
    text_directions.configure(font=("Helvetica", 10), spacing1=5, spacing3=5)

# ------------------------------
# GUI Setup
# ------------------------------
app = tb.Window(themename="flatly")
app.title("Filipino Guys - Enhanced Map Quest")
app.geometry("600x750")

# Create canvas and scrollbar for scrolling
canvas = tk.Canvas(app, highlightthickness=0)
scrollbar = ttk.Scrollbar(app, orient="vertical", command=canvas.yview)
scrollable_frame = ttk.Frame(canvas)

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

# Bind mousewheel for scrolling
def _on_mousewheel(event):
    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
canvas.bind_all("<MouseWheel>", _on_mousewheel)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Main container with padding
main_container = ttk.Frame(scrollable_frame, padding=30)
main_container.pack(fill="both", expand=True)

# Content wrapper for max-width on large screens
content_wrapper = ttk.Frame(main_container)
content_wrapper.pack(fill="both", expand=True)

def center_content(event=None):
    width = app.winfo_width()
    if width > 900:
        # Center content on wide screens
        max_width = 800
        padding_x = (width - max_width) // 2
        content_wrapper.pack_configure(padx=padding_x)
    else:
        # Full width on narrow screens
        content_wrapper.pack_configure(padx=0)

app.bind("<Configure>", center_content)

# Header
header = ttk.Label(content_wrapper, text="Enhanced Map Quest", font=("Helvetica", 24, "bold"))
header.pack(pady=(0, 20))

# Input Card
input_card = ttk.Frame(content_wrapper, relief="flat", padding=20)
input_card.pack(fill="x", pady=(0, 15))

ttk.Label(input_card, text="From", font=("Helvetica", 10)).grid(row=0, column=0, sticky="w", pady=(0, 5))
entry_start = ttk.Entry(input_card, width=45, font=("Helvetica", 11))
entry_start.grid(row=1, column=0, pady=(0, 15), sticky="ew")

ttk.Label(input_card, text="To", font=("Helvetica", 10)).grid(row=2, column=0, sticky="w", pady=(0, 5))
entry_end = ttk.Entry(input_card, width=45, font=("Helvetica", 11))
entry_end.grid(row=3, column=0, pady=(0, 15), sticky="ew")

input_card.columnconfigure(0, weight=1)

# Options row
options_frame = ttk.Frame(input_card)
options_frame.grid(row=4, column=0, sticky="ew", pady=(0, 15))

vehicle_frame = ttk.Frame(options_frame)
vehicle_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
ttk.Label(vehicle_frame, text="Vehicle", font=("Helvetica", 10)).pack(anchor="w", pady=(0, 5))
combo_vehicle = ttk.Combobox(vehicle_frame, values=["Car", "Bike", "Foot"], state="readonly", width=15)
combo_vehicle.current(0)
combo_vehicle.pack(anchor="w")

units_frame = ttk.Frame(options_frame)
units_frame.pack(side="left", fill="x", expand=True)
ttk.Label(units_frame, text="Units", font=("Helvetica", 10)).pack(anchor="w", pady=(0, 5))
combo_units = ttk.Combobox(units_frame, values=["km", "miles"], state="readonly", width=15)
combo_units.current(0)
combo_units.pack(anchor="w")

# Get Route Button
btn_route = ttk.Button(input_card, text="Get Route", bootstyle="primary", command=get_route)
btn_route.grid(row=5, column=0, pady=(5, 0), sticky="ew")

# Summary Card (initially hidden)
summary_frame = ttk.LabelFrame(content_wrapper, text="Summary", padding=20)

# Route info
route_info = ttk.Frame(summary_frame)
route_info.pack(fill="x", pady=(0, 15))

from_frame = ttk.Frame(route_info)
from_frame.pack(fill="x", pady=5)
ttk.Label(from_frame, text="From", font=("Helvetica", 9), foreground="gray").pack(anchor="w")
lbl_from = ttk.Label(from_frame, text="-", font=("Helvetica", 11))
lbl_from.pack(anchor="w")

to_frame = ttk.Frame(route_info)
to_frame.pack(fill="x", pady=5)
ttk.Label(to_frame, text="To", font=("Helvetica", 9), foreground="gray").pack(anchor="w")
lbl_to = ttk.Label(to_frame, text="-", font=("Helvetica", 11))
lbl_to.pack(anchor="w")

# Stats grid
stats_grid = ttk.Frame(summary_frame)
stats_grid.pack(fill="x")

# Mode
mode_frame = ttk.Frame(stats_grid, relief="solid", borderwidth=1, padding=10)
mode_frame.grid(row=0, column=0, padx=(0, 5), pady=5, sticky="nsew")
ttk.Label(mode_frame, text="Mode", font=("Helvetica", 9), foreground="gray").pack()
lbl_mode = ttk.Label(mode_frame, text="-", font=("Helvetica", 12, "bold"))
lbl_mode.pack()

# Distance
dist_frame = ttk.Frame(stats_grid, relief="solid", borderwidth=1, padding=10)
dist_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
ttk.Label(dist_frame, text="Distance", font=("Helvetica", 9), foreground="gray").pack()
lbl_distance = ttk.Label(dist_frame, text="-", font=("Helvetica", 12, "bold"))
lbl_distance.pack()

# Duration
dur_frame = ttk.Frame(stats_grid, relief="solid", borderwidth=1, padding=10)
dur_frame.grid(row=0, column=2, padx=(5, 0), pady=5, sticky="nsew")
ttk.Label(dur_frame, text="Duration", font=("Helvetica", 9), foreground="gray").pack()
lbl_duration = ttk.Label(dur_frame, text="-", font=("Helvetica", 12, "bold"))
lbl_duration.pack()

stats_grid.columnconfigure(0, weight=1)
stats_grid.columnconfigure(1, weight=1)
stats_grid.columnconfigure(2, weight=1)

# Fuel info (for car only)
fuel_frame = ttk.Frame(summary_frame)
fuel_frame.pack(fill="x", pady=(15, 0))

fuel_grid = ttk.Frame(fuel_frame)
fuel_grid.pack(fill="x")

fuel_left = ttk.Frame(fuel_grid, relief="solid", borderwidth=1, padding=10)
fuel_left.grid(row=0, column=0, padx=(0, 5), sticky="nsew")
ttk.Label(fuel_left, text="Fuel", font=("Helvetica", 9), foreground="gray").pack()
lbl_fuel = ttk.Label(fuel_left, text="-", font=("Helvetica", 12, "bold"), foreground="green")
lbl_fuel.pack()

cost_right = ttk.Frame(fuel_grid, relief="solid", borderwidth=1, padding=10)
cost_right.grid(row=0, column=1, padx=(5, 0), sticky="nsew")
ttk.Label(cost_right, text="Est. Cost", font=("Helvetica", 9), foreground="gray").pack()
lbl_cost = ttk.Label(cost_right, text="-", font=("Helvetica", 12, "bold"), foreground="green")
lbl_cost.pack()

fuel_grid.columnconfigure(0, weight=1)
fuel_grid.columnconfigure(1, weight=1)

# Directions Frame (initially hidden)
directions_frame = ttk.LabelFrame(content_wrapper, text="Directions", padding=20)

text_directions = scrolledtext.ScrolledText(directions_frame, width=55, height=12, wrap=tk.WORD, font=("Helvetica", 10))
text_directions.pack(fill="both", expand=True)

app.mainloop()