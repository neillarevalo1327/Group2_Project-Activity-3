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
    lbl_from.config(text=f"From: {loc1}")
    lbl_to.config(text=f"To: {loc2}")
    lbl_mode.config(text=f"Mode: {vehicle_icon} {vehicle.title()}")
    lbl_distance.config(text=f"Distance: {distance_str}")
    lbl_duration.config(text=f"Duration: {hr:02d}:{minutes:02d}:{sec:02d}")

    if vehicle == "car":
        avg_fuel_eff = 12  # km per liter
        fuel_used = km / avg_fuel_eff
        est_cost = fuel_used * 70  # PHP per liter
        lbl_fuel.config(
            text=f"Fuel: {fuel_used:.2f} L | Cost: ₱{est_cost:.2f}",
            foreground="green"
        )
    else:
        lbl_fuel.config(text="")

    # ------------------------------
    # Directions with Icons and Colors
    # ------------------------------
    text_directions.delete(1.0, tk.END)
    for step in paths_data["paths"][0]["instructions"]:
        path = step["text"]
        step_km = step["distance"] / 1000
        sign = step.get("sign", None)

        if sign == 0:  # Continue
            icon, tag = "⬆️", "straight"
        elif sign == -2:  # Left
            icon, tag = "⬅️", "left"
        elif sign == -1:  # Slight left
            icon, tag = "↙️", "left"
        elif sign == -3:  # Sharp left
            icon, tag = "↖️", "left"
        elif sign == 2:  # Right
            icon, tag = "➡️", "right"
        elif sign == 1:  # Slight right
            icon, tag = "↘️", "right"
        elif sign == 3:  # Sharp right
            icon, tag = "↗️", "right"
        elif sign == 4:  # Destination reached
            icon, tag = "🏁", "dest"
        elif sign == 6:  # Roundabout
            icon, tag = "🔄", "roundabout"
        else:
            icon, tag = "➡️", "straight"

        if unit == "km":
            step_text = f"{icon} {path} ({step_km:.1f} km)\n"
        else:
            step_text = f"{icon} {path} ({step_km/1.61:.1f} miles)\n"

        text_directions.insert(tk.END, step_text, tag)

    # Add color tags
    text_directions.tag_config("straight", foreground="green")
    text_directions.tag_config("right", foreground="blue")
    text_directions.tag_config("left", foreground="red")
    text_directions.tag_config("roundabout", foreground="orange")
    text_directions.tag_config("dest", foreground="purple", font=("Helvetica", 11, "bold"))

# ------------------------------
# GUI Setup
# ------------------------------
app = tb.Window(themename="cosmo")
app.title("Route Planner - GraphHopper")
app.geometry("750x650")

frame = ttk.Frame(app, padding=20)
frame.pack(fill="both", expand=True)

# Input Fields
ttk.Label(frame, text="Starting Location:").grid(row=0, column=0, sticky="w")
entry_start = ttk.Entry(frame, width=50)
entry_start.grid(row=0, column=1, pady=5)

ttk.Label(frame, text="Destination:").grid(row=1, column=0, sticky="w")
entry_end = ttk.Entry(frame, width=50)
entry_end.grid(row=1, column=1, pady=5)

ttk.Label(frame, text="Vehicle:").grid(row=2, column=0, sticky="w")
combo_vehicle = ttk.Combobox(frame, values=["car", "bike", "foot"], state="readonly")
combo_vehicle.current(0)
combo_vehicle.grid(row=2, column=1, pady=5, sticky="w")

ttk.Label(frame, text="Units:").grid(row=3, column=0, sticky="w")
combo_units = ttk.Combobox(frame, values=["km", "miles"], state="readonly")
combo_units.current(0)
combo_units.grid(row=3, column=1, pady=5, sticky="w")

# Buttons
btn_route = ttk.Button(frame, text="Get Route", bootstyle="success", command=get_route)
btn_route.grid(row=4, column=1, pady=10, sticky="w")

# Trip Summary Card
summary_frame = ttk.LabelFrame(frame, text=" 📋 Trip Summary ", padding=15)
summary_frame.grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)

lbl_from = ttk.Label(summary_frame, text="From: -", font=("Helvetica", 11))
lbl_from.pack(anchor="w")
lbl_to = ttk.Label(summary_frame, text="To: -", font=("Helvetica", 11))
lbl_to.pack(anchor="w")
lbl_mode = ttk.Label(summary_frame, text="Mode: -", font=("Helvetica", 11, "bold"))
lbl_mode.pack(anchor="w")
lbl_distance = ttk.Label(summary_frame, text="Distance: -", font=("Helvetica", 11))
lbl_distance.pack(anchor="w")
lbl_duration = ttk.Label(summary_frame, text="Duration: -", font=("Helvetica", 11))
lbl_duration.pack(anchor="w")
lbl_fuel = ttk.Label(summary_frame, text="", font=("Helvetica", 11, "bold"))
lbl_fuel.pack(anchor="w", pady=5)

# Directions
ttk.Label(frame, text="Step-by-Step Directions:", font=("Helvetica", 12, "bold")).grid(row=6, column=0, columnspan=2, sticky="w")
text_directions = scrolledtext.ScrolledText(frame, width=80, height=15, wrap=tk.WORD)
text_directions.grid(row=7, column=0, columnspan=2, pady=10)

app.mainloop()
