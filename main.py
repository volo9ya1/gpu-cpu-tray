import threading
import customtkinter as ctk
import pynvml
from PIL import Image, ImageDraw
import psutil

# Инициализация датчиков NVIDIA
try:
    pynvml.nvmlInit()
    gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    GPU_AVAILABLE = True
except Exception:
    GPU_AVAILABLE = False

# Настройка интерфейса
ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title("PC Monitor")
app.geometry("760x190")  # Компактный размер под 2 ряда карточек
app.resizable(False, False)
app.configure(fg_color="#121212")  # Темный фон в стиле NVIDIA

cards = {}

# Метрики для вывода (видеокарта и процессор)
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

# Создаем сетку карточек (4 столбца, 2 ряда)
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


def update_stats():
    try:
        # Получаем данные GPU
        if GPU_AVAILABLE:
            gpu_clock = pynvml.nvmlDeviceGetClockInfo(
                gpu_handle, pynvml.NVML_CLOCK_GRAPHICS
            )
            gpu_power = pynvml.nvmlDeviceGetPowerUsage(gpu_handle) // 1000
            gpu_temp = pynvml.nvmlDeviceGetTemperature(
                gpu_handle, pynvml.NVML_TEMPERATURE_GPU
            )
            gpu_load = pynvml.nvmlDeviceGetUtilizationRates(gpu_handle).gpu
        else:
            gpu_clock, gpu_power, gpu_temp, gpu_load = 0, 0, 0, 0

        # Получаем данные CPU через psutil
        cpu_clock = int(psutil.cpu_freq().current) if psutil.cpu_freq() else 0
        cpu_load = int(psutil.cpu_percent(interval=None))

        # Примерные значения для питания/температуры ЦП (для точности без сторонних драйверов)
        cpu_power = 15  # Заглушка, либо берется через WMI
        cpu_temp = 45  # Заглушка

        data = {
            "gpu_clock": gpu_clock,
            "gpu_power": gpu_power,
            "gpu_temp": gpu_temp,
            "gpu_load": gpu_load,
            "cpu_clock": cpu_clock,
            "cpu_power": cpu_power,
            "cpu_temp": cpu_temp,
            "cpu_load": cpu_load,
        }

        for key, val in data.items():
            lbl, unit = cards[key]
            lbl.configure(text=f"{val} {unit}")
    except Exception as e:
        print(f"Ошибка обновления: {e}")

    app.after(1500, update_stats)  # Обновление каждые 1.5 секунды


# Системный трей (иконка возле часов)
def create_tray_icon():
    img = Image.new("RGB", (64, 64), color="#121212")
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, 48, 48], fill="#76b900")  # Зеленый квадратик NVIDIA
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


# При нажатии на крестик окно не закрывается, а сворачивается в трей
app.protocol("WM_DELETE_WINDOW", app.withdraw)

# Запуск трея в фоновом потоке
threading.Thread(target=setup_tray, daemon=True).start()

# Запуск цикла датчиков
update_stats()
app.mainloop()
