# Pantalla GUI para datos de sensores Arduino. Ejecutar mientras el sketch de Arduino está en marcha y enviando datos en el formato "KEY:VALUE\n".
import tkinter as tk
import serial

PORT = "COM9"      # Arduino IDE → Herramientas → Puerto. Mac/Linux: /dev/tty...
BAUD = 9600

ser = serial.Serial(PORT, BAUD, timeout=1)

# clave -> (nombre visible, unidad)
SENSORS = {
    "US":    ("Sensor Ultrasonico", "cm"),
    "DHT_T": ("Temperatura (DHT11)", "C"),
    "DHT_H": ("Humedad", "%"),
    "SOUND": ("Sonido", ""),
    "POT":   ("Potenciometro", ""),
}

root = tk.Tk()
root.title("Sensores en vivo")
root.configure(bg="black")
root.attributes("-fullscreen", True)
root.bind("<Escape>", lambda e: root.destroy())  # presionar Esc para salir

tiles = {}
cols = 3
for i, (key, (name, unit)) in enumerate(SENSORS.items()):
    frame = tk.Frame(root, bg="#111", bd=2, relief="ridge")
    frame.grid(row=i // cols, column=i % cols, padx=10, pady=10, sticky="nsew")
    tk.Label(frame, text=name, font=("Arial", 22), fg="#aaa", bg="#111").pack(pady=(20, 5))
    val = tk.Label(frame, text="--", font=("Arial", 60, "bold"), fg="lime", bg="#111")
    val.pack(pady=(0, 20))
    tiles[key] = (val, unit)

for c in range(cols):
    root.grid_columnconfigure(c, weight=1)
for r in range((len(SENSORS) + cols - 1) // cols):
    root.grid_rowconfigure(r, weight=1)

def update():
    try:
        line = ser.readline().decode().strip()
        if ":" in line:
            key, raw = line.split(":", 1)
            if key in tiles:
                val_label, unit = tiles[key]
                try:
                    num = float(raw)
                    text = "sin lectura" if num < 0 else f"{num:.0f} {unit}".strip()
                    val_label.config(text=text)
                except ValueError:
                    pass
    except (UnicodeDecodeError, ValueError):
        pass
    root.after(20, update)

update()
root.mainloop()