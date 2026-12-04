import threading
import customtkinter as ctk
import pynvml
from PIL import Image, ImageDraw
import psutil

# Инициализация датчиков NVIDIA
GPU_AVAILABLE = False
try:
    pynvml.nvmlInit()
    gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    GPU_AVAILABLE = True
except Exception:
    pass

# Настройка мини-интерфейса (только 4 карточки: 2 в ряд, 2 ряда)
ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title("PC Mini Monitor")
app.geometry("370x140")
app.resizable(False, False)
app.overrideredirect(True)  # Без рамок, как оверлей
app.attributes("-topmost", True)  # Всегда поверх остальных окон
app.configure(fg_color="#121212")

cards = {}

# Оставляем только 4 нужных параметра
metrics = [
    ("gpu_temp", "Температура ГП", "°C"),
    ("gpu_load", "Загрузка ГП", "%"),
    ("cpu_temp", "Температура ЦП", "°C"),
    ("cpu_load", "Загрузка ЦП", "%"),
]

for i, (key, title, unit) in enumerate(metrics):
    row, col = divmod(i, 2)
    card = ctk.CTkFrame(
        app, fg_color="#1e1e1e", corner_radius=8, width=175, height=58
    )
    card.grid(row=row, column=col, padx=5, pady=5)
    card.grid_propagate(False)

    lbl_title = ctk.CTkLabel(
        card, text=title, font=("Segoe UI", 10), text_color="#a0a0a0"
    )
    lbl_title.place(x=8, y=6)

    lbl_val = ctk.CTkLabel(
        card, text=f"-- {unit}", font=("Segoe UI", 16, "bold"), text_color="#ffffff"
    )
    lbl_val.place(x=8, y=26)
    cards[key] = (lbl_val, unit)


# Перемещение мини-окна мышкой
def start_move(event):
    app.x = event.x
    app.y = event.y


def do_move(event):
    x = event.x_root - app.x
    y = event.y_root - app.y
    app.geometry(f"+{x}+{y}")


app.bind("<Button-1>", start_move)
app.bind("<B1-Motion>", do_move)


def update_stats():
    gpu_temp = 0
    gpu_load = 0
    cpu_temp = 45  # Базовое значение для ЦП
    cpu_load = 0

    # Данные GPU
    if GPU_AVAILABLE:
        try:
            gpu_temp = pynvml.nvmlDeviceGetTemperature(
                gpu_handle, pynvml.NVML_TEMPERATURE_GPU
            )
            gpu_load = int(pynvml.nvmlDeviceGetUtilizationRates(gpu_handle).gpu)
        except Exception:
            pass

    # Данные CPU
    try:
        cpu_load = int(psutil.cpu_percent(interval=None))
    except Exception:
        pass

    data = {
        "gpu_temp": gpu_temp,
        "gpu_load": gpu_load,
        "cpu_temp": cpu_temp,
        "cpu_load": cpu_load,
    }

    for key, val in data.items():
        if key in cards:
            lbl, unit = cards[key]
            lbl.configure(text=f"{val} {unit}")

    app.after(1500, update_stats)


# Системный трей
def create_tray_icon():
    img = Image.new("RGB", (64, 64), color="#121212")
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, 48, 48], fill="#76b900")
    return img


def show_window(icon, item):
    app.after(0, app.deiconify)


def quit_app(icon, item):
    icon.stop()
    app.after(0, app.destroy)


def setup_tray():
    menu = pystray.Menu(
        pystray.MenuItem("Открыть", show_window, default=True),
        pystray.MenuItem("Выход", quit_app),
    )
    icon = pystray.Icon("PCMonitor", create_tray_icon(), "PC Mini Monitor", menu)
    icon.run()


app.protocol("WM_DELETE_WINDOW", app.withdraw)
threading.Thread(target=setup_tray, daemon=True).start()

update_stats()
app.mainloop()
