import customtkinter as ctk
import pynvml
import psutil

# Инициализация датчиков NVIDIA
GPU_AVAILABLE = False
try:
    pynvml.nvmlInit()
    gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    GPU_AVAILABLE = True
except Exception:
    pass

# Настройка темы
ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title("PC Monitor // Cyber HUD")
app.geometry("420x180")
app.minsize(380, 150)
app.resizable(True, True)
app.configure(fg_color="#0b0f19")  # Глубокий темно-синий кибер-фон

cards = {}

metrics = [
    ("gpu_temp", "ТЕМПЕРАТУРА ГП", "°C", "#00ffcc"),  # Неоновый бирюзовый
    ("gpu_load", "ЗАГРУЗКА ГП", "%", "#00ffcc"),
    ("cpu_temp", "ТЕМПЕРАТУРА ЦП", "°C", "#76b900"),  # Зеленый акцент
    ("cpu_load", "ЗАГРУЗКА ЦП", "%", "#76b900"),
]

app.grid_columnconfigure((0, 1), weight=1)
app.grid_rowconfigure((0, 1), weight=1)

for i, (key, title, unit, accent_color) in enumerate(metrics):
    row, col = divmod(i, 2)

    # Карточка с тонкой цветной рамкой в стиле киберпанк
    card = ctk.CTkFrame(
        app,
        fg_color="#131b2e",
        corner_radius=12,
        border_width=1,
        border_color="#1f2c4d",
    )
    card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

    lbl_title = ctk.CTkLabel(
        card, text=title, font=("Segoe UI", 10, "bold"), text_color="#64748b"
    )
    lbl_title.pack(anchor="w", padx=14, pady=(10, 0))

    lbl_val = ctk.CTkLabel(
        card,
        text=f"-- {unit}",
        font=("Segoe UI", 22, "bold"),
        text_color=accent_color,
    )
    lbl_val.pack(anchor="w", padx=14, pady=(0, 10))

    cards[key] = lbl_val


def update_stats():
    gpu_temp = 0
    gpu_load = 0
    cpu_temp = 45
    cpu_load = 0

    if GPU_AVAILABLE:
        try:
            gpu_temp = pynvml.nvmlDeviceGetTemperature(
                gpu_handle, pynvml.NVML_TEMPERATURE_GPU
            )
            gpu_load = int(pynvml.nvmlDeviceGetUtilizationRates(gpu_handle).gpu)
        except Exception:
            pass

    try:
        cpu_load = int(psutil.cpu_percent(interval=None))
    except Exception:
        pass

    data = {
        "gpu_temp": f"{gpu_temp} °C",
        "gpu_load": f"{gpu_load} %",
        "cpu_temp": f"{cpu_temp} °C",
        "cpu_load": f"{cpu_load} %",
    }

    for key, val in data.items():
        if key in cards:
            cards[key].configure(text=val)

    app.after(1500, update_stats)


update_stats()
app.mainloop()
