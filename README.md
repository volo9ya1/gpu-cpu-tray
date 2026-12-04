# 🌡️ gpu-cpu-tray

> **Lightweight 24/7 Windows system tray utility for real-time CPU & GPU monitoring with a clean dark UI inspired by NVIDIA App.**  
> **Легкая утилита 24/7 в системный трей Windows для мониторинга температур, частот и загрузки ГП/ЦП с темным интерфейсом в стиле NVIDIA App.**

---

## ✨ Features / Возможности

* **Real-Time Metrics / Метрики в реальном времени:** GPU/CPU clocks, temperatures, power draw, and load percentages.
* **NVIDIA App Aesthetic / Стиль NVIDIA App:** Dark minimalist card grid (`#121212` / `#1e1e1e`) that blends into Windows 11.
* **24/7 System Tray / Работа в трее:** Minimizes to the system tray on close without cluttering the taskbar.
* **Auto-Build via GitHub Actions / Автосборка .exe:** Every push to `main` automatically compiles a standalone Windows executable.

---

## 📥 Download & Run / Скачивание и запуск

1. Go to the **[Actions](../../actions)** tab in this repository.
2. Click on the latest successful **Build EXE** workflow run.
3. Download the **`PCMonitor-App`** artifact at the bottom of the page and extract `PCMonitor.exe`.
4. Run `PCMonitor.exe` — the icon will appear in your Windows system tray near the clock.

---

## 🚀 24/7 Autostart with Windows / Автозапуск вместе с системой

To run the app silently at startup alongside NVIDIA App with full sensor permissions:

1. Press `Win + R`, type `taskschd.msc`, and press **Enter** (Task Scheduler / Планировщик заданий).
2. Click **Create Task...** (Создать задачу) on the right panel.
3. **General (Общие):** Name it `PCMonitor` and check **Run with highest privileges** (Выполнять с наивысшими правами).
4. **Triggers (Триггеры):** Click **New...** and select **At log on** (При входе в систему).
5. **Actions (Действия):** Click **New...**, choose **Start a program**, and browse to your `PCMonitor.exe`.
6. Click **OK** to save.

---

## 🛠️ Run from Source / Запуск из исходников

```bash
git clone [https://github.com/ВАШ_НИК/НАЗВАНИЕ_РЕПОЗИТОРИЯ.git](https://github.com/ВАШ_НИК/НАЗВАНИЕ_РЕПОЗИТОРИЯ.git)
cd НАЗВАНИЕ_РЕПОЗИТОРИЯ
pip install -r requirements.txt
python main.py
