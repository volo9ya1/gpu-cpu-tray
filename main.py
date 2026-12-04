import threading
import customtkinter as ctk
import psutil
from PIL import Image, ImageDraw

# Попытка импорта датчиков NVIDIA
GPU_NVIDIA_AVAILABLE = False
try:
    import pynvml

    pynvml.nvmlInit()
    gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    GPU_NVIDIA_AVAILABLE = True
except Exception:
    pass

# Попытка импорта универсального мониторинга GPU (подходит для AMD и других)
GPU_GENERIC_AVAILABLE = False
try:
    import GPUtil

    GPU_GENERIC_AVAILABLE = True
except Exception:
    pass

# Настройка интерфейса (12 карточек: 4 в ряд, 3 ряда)
ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title("PC Monitor")
app.geometry("760x280")
app.resizable(False, False)
app.overrideredirect(True)
app.configure(fg_color="#121212")

cards = {}

metrics = [
    ("gpu_clock", "Рабочая частота ГП", "МГц"),
    ("gpu_power", "Энергопотребление ГП", "Вт"),
    ("gpu_temp", "Температура ГП", "°C"),
    ("gpu_voltage", "Напряжение ГП", "В"),
    ("gpu_mem_clock", "Частота видеопамяти", "МГц"),
    ("gpu_load", "Степень загрузки ГП", "%"),
    ("gpu_fan", "Обороты вентилятора ГП", "об/мин"),
    ("cpu_clock", "Рабочая частота ЦП", "МГц"),
    ("cpu_power", "Питание ЦП", "Вт"),
    ("cpu_temp", "Температура ЦП", "°C"),
    ("cpu_load", "Степень загрузки ЦП", "%"),
]

for i, (key, title, unit) in enumerate(metrics):
    row, col = divmod(i, 4)
    card = ctk.CTkFrame(
        app, fg_color="#1e1e1e", corner_radius=10, width=178, height=75
    )
    card.grid(row=row, column=col, padx=6, pady=6)
    card.grid_propagate(False)

    lbl_title = ctk.CTkLabel(
        card, text=title, font=("Segoe UI", 11), text_color="#a0a0a0"
    )
    lbl_title.place(x=10, y=8)

    lbl_val = ctk.CTkLabel(
        card, text=f"-- {unit}", font=("Segoe UI", 18, "bold"), text_color="#ffffff"
    )
    lbl_val.place(x=10, y=38)
    cards[key] = (lbl_val, unit)


# Перемещение окна мышкой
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
    data = {
        "gpu_clock": 0,
        "gpu_power": 0,
        "gpu_temp": 0,
        "gpu_voltage": 0.0,
        "gpu_mem_clock": 0,
        "gpu_load": 0,
        "gpu_fan": 0,
        "cpu_clock": 0,
        "cpu_power": 0,
        "cpu_temp": 0,
        "cpu_load": 0,
    }

    # 1. Если видеокарта NVIDIA
    if GPU_NVIDIA_AVAILABLE:
        try:
            data["gpu_clock"] = pynvml.nvmlDeviceGetClockInfo(
                gpu_handle, pynvml.NVML_CLOCK_GRAPHICS
            )
            data["gpu_power"] = round(
                pynvml.nvmlDeviceGetPowerUsage(gpu_handle) / 1000.0, 1
            )
            data["gpu_temp"] = pynvml.nvmlDeviceGetTemperature(
                gpu_handle, pynvml.NVML_TEMPERATURE_GPU
            )
            data["gpu_mem_clock"] = pynvml.nvmlDeviceGetClockInfo(
                gpu_handle, pynvml.NVML_CLOCK_MEM
            )
            data["gpu_load"] = int(
                pynvml.nvmlDeviceGetUtilizationRates(gpu_handle).gpu
            )
            try:
                data["gpu_fan"] = pynvml.nvmlDeviceGetFanSpeed(gpu_handle)
            except Exception:
                pass
        except Exception:
            pass

    # 2. Если видеокарта AMD / другие (через GPUtil, если NVIDIA не активна)
    elif GPU_GENERIC_AVAILABLE:
        try:
            gpus = GPUtil.getGPUs()
            if gpus:
                gpu = gpus[0]
                data["gpu_load"] = int(gpu.load * 100)
                data["gpu_temp"] = int(gpu.temperature)
        except Exception:
            pass

    # Данные CPU через psutil
    try:
        freq = psutil.cpu_freq()
        data["cpu_clock"] = int(freq.current) if freq else 0
        data["cpu_load"] = int(psutil.cpu_percent(interval=None))
    except Exception:
        pass

    # Обновляем интерфейс
    for key, val in data.items():
        if key in cards:
            lbl, unit = cards[key]
            lbl.configure(text=f"{val} {unit}")

    app.after(1500, update_stats)


# Системный трей
def create_tray_icon():
    img = Image.new("RGB", (64, 64), color="#121212")
    d = ImageDraw.Draw(img)
    # Красный акцент для AMD или зеленый для NVIDIA (делаем универсальный стиль)
    d.rectangle([16, 16, 48, 48], fill="#ed1c24")  # Красный цвет AMD Radeon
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
    icon = pystray.Icon("PCMonitor", create_tray_icon(), "PC Monitor", menu)
    icon.run()


app.protocol("WM_DELETE_WINDOW", app.withdraw)
threading.Thread(target=setup_tray, daemon=True).start()

update_stats()
app.mainloop()
