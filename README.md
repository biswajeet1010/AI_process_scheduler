<<<<<<< HEAD
# 🧠 AI-Powered Process Scheduler
=======
﻿# 🧠 AI-Powered Process Scheduler
>>>>>>> 364f78d (Add aging, psutil live monitoring, and Chart.js comparison dashboards)

A **web-based CPU scheduling simulator** that enhances classical operating system scheduling algorithms using **Machine Learning–based burst time prediction**, **starvation-preventing priority aging**, **live OS telemetry capture via `psutil`**, and **interactive Chart.js comparison dashboards**.

---

## 📌 Overview

CPU scheduling determines which process executes on the CPU and when. Traditional scheduling algorithms such as First Come First Serve (FCFS), Shortest Job First (SJF), and Round Robin rely on fixed heuristics or require prior knowledge of CPU burst times.

This project addresses those gaps by combining:
- **ML burst time prediction** using a trained **Random Forest Regressor** on live or custom process telemetry (`cpu_percent`, `io_read_bytes`, `io_write_bytes`, `io_read_count`, `io_write_count`, `num_ctx_switches_voluntary`).
- **Dynamic priority scheduling with aging** (`effective_priority = base_score - aging_factor * wait_time`) to prevent long-waiting processes from starving.
- **Live system monitoring (`psutil`)** via `/api/live-processes` to fetch active OS processes straight into the AI Scheduler table.
- **Multi-algorithm comparison dashboards** powered by **Chart.js** for both **Basic Scheduler** (`FCFS`, `SJF`, `Round Robin`) and **AI Scheduler** (`FCFS`, `SJF`, `Round Robin`, `AI Priority (No Aging)`, and `AI Priority (With Aging)`).

---

## ✨ Features

### 🔹 Classical Scheduling Algorithms (Basic Scheduler)
- **First Come First Serve (FCFS):** Non-preemptive scheduling ordered by arrival time.
- **Shortest Job First (SJF):** Selects the shortest available job to reduce average waiting time.
- **Round Robin (RR):** Time-sliced scheduling with a configurable time quantum.
- **Basic Comparison Dashboard:** Side-by-side bar charts comparing average waiting time, average turnaround time, CPU utilization, and throughput across `FCFS`, `SJF`, and `Round Robin`.

### 🔹 ML-Enhanced Scheduling & Live Telemetry (AI Scheduler)
- **Live OS Process Capture (`psutil`):** Fetches active system processes via `GET /api/live-processes` and maps them to model features and relative arrival times.
- **CPU Burst Time Prediction:** Uses a `scikit-learn` **Random Forest Regressor** (`models/ml_burst.py`) to predict burst times from process metrics.
- **Dynamic Priority Scheduler with Aging:** Computes priority dynamically using predicted burst time, arrival time, and wait time multiplied by a configurable **Aging Factor** (`0` disables aging; higher values boost waiting processes faster).
- **Full Algorithm Comparison Dashboard:** Compares classical schedulers against **AI Priority (No Aging)** and **AI Priority (With Aging)** on the same workload using **Chart.js** bar charts.

### 🔹 Scheduling Metrics
- Completion Time (`CT`), Turnaround Time (`TAT`), and Waiting Time (`WT`) per process
- Average Waiting Time and Average Turnaround Time
- CPU Utilization and Throughput
- Visual comparison charts across algorithms

---

## 🖼️ Web Interface

The web interface provides two modes in the top navigation bar:
- **Basic Scheduler:** Manual arrival/burst time entry, `FCFS` / `SJF` / `Round Robin` execution, and basic algorithm comparison charts.
- **AI Scheduler:** Manual or `psutil` live process entry, configurable **Aging Factor**, AI priority scheduling output, and full multi-algorithm comparison charts.

![AI-Powered Process Scheduler Demo](extra/demo.png)

---

## 🛠️ Tech Stack

### Backend & Scheduling
- **Python** & **Flask** (`flask-cors`)
- **NumPy** & **Pandas**
- **psutil** (live OS process inspection)

### Machine Learning
- **scikit-learn** (Random Forest Regressor)
- **joblib** (model loading/persistence)
- **stable-baselines3** & **shimmy**

### Frontend
- **HTML5**, **Bootstrap 5**, and modular **ES6 JavaScript** (`api.js`, `state.js`, `handlers.js`, `ui.js`, `main.js`)
- **Chart.js** (comparison bar charts)

---

## 📦 Installation

### Prerequisites
- Python 3.8+

### 1️⃣ Clone the Repository
```bash
git clone [https://github.com/yourusername/AI-Powered-Process-Scheduling.git](https://github.com/yourusername/AI-Powered-Process-Scheduling.git)
<<<<<<< HEAD
cd AI-Powered-Process-Scheduling
=======
cd AI-Powered-Process-Scheduling
>>>>>>> 364f78d (Add aging, psutil live monitoring, and Chart.js comparison dashboards)
