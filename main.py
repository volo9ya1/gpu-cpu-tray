import threading
import customtkinter as ctk
import pynvml
from PIL import Image, ImageDraw
import psutil

# Инициализация датчиков NVIDIA с защитой от ошибок
GPU_AVAILABLE = False
try:
    pynvml.nvmlInit()
    gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    GPU_AVAILABLE = True
except Exception:
    pass

# Настройка интерфейса
ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title("PC Monitor")
app.geometry("760x190")
app.resizable(False, False)

# Убираем стандартную рамку окна Windows (делаем бесшовным)
app.overrideredirect(True)
app.configure(fg_color="#121212")

cards = {}

metrics = [
    ("gpu_clock", "Частота ГП", "МГц"),
    ("gpu_power", "Энергопотребление ГП", "Вт"),
    ("gpu_temp", "Температура ГП", "°C"),
    ("gpu_load", "Загрузка ГП", "%"),
    ("cpu_clock", "Частота ЦП", "МГц"),
    ("cpu_power", "Питание ЦП", "Вт"),
    ("cpu_temp", "Температура ЦП", "°C"),
    ("cpu_load", "Загрузка ЦП", "%"),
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

app.grid_columnconfigure((0, 1, 2, 3), weight=1)
app.grid_rowconfigure((0, 1), weight=1)


# Функция чтобы можно было двигать окно мышкой (так как рамки нет)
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
    gpu_clock, gpu_power, gpu_temp, gpu_load = 0, 0, 0, 0
    cpu_clock, cpu_load = 0, 0

    # Получаем данные GPU
    if GPU_AVAILABLE:
        try:
            gpu_clock = pynvml.nvmlDeviceGetClockInfo(
                gpu_handle, pynvml.NVML_CLOCK_GRAPHICS
            )
            gpu_power = pynvml.nvmlDeviceGetPowerUsage(gpu_handle) // 1000
            gpu_temp = pynvml.nvmlDeviceGetTemperature(
                gpu_handle, pynvml.NVML_TEMPERATURE_GPU
            )
            gpu_load = pynvml.nvmlDeviceGetUtilizationRates(gpu_handle).gpu
        except Exception:
            pass

    # Получаем данные CPU через psutil
    try:
        freq = psutil.cpu_freq()
        cpu_clock = int(freq.current) if freq else 0
        cpu_load = int(psutil.cpu_percent(interval=None))
    except Exception:
        pass

    data = {
        "gpu_clock": gpu_clock,
        "gpu_power": gpu_power,
        "gpu_temp": gpu_temp,
        "gpu_load": gpu_load,
        "cpu_clock": cpu_clock,
        "cpu_power": 0,  # Заглушка для питания ЦП без WMI драйверов
        "cpu_temp": 0,  # Заглушка для температуры ЦП без LibreHardwareMonitor
        "cpu_load": cpu_load,
    }

    for key, val in data.items():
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
    icon = pystray.Icon("PCMonitor", create_tray_icon(), "PC Monitor", menu)
    icon.run()


app.protocol("WM_DELETE_WINDOW", app.withdraw)
threading.Thread(target=setup_tray, daemon=True).start()

update_stats()
app.mainloop()
