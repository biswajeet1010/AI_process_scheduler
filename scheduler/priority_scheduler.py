import numpy as np
from .process import Process
from models.ml_burst import predict_burst_time


# Tunable weights
ALPHA = 1.0    # importance of predicted burst time
GAMMA = 0.05   # tie-breaker / bias on arrival time
DEFAULT_AGING_FACTOR = 0.3  # priority reduction per unit of waiting time


def compute_metrics(schedule):
    cpu_busy_time = sum(p["burst_time"] for p in schedule)
    total_time = max(p["completion_time"] for p in schedule)

    return {
        "avg_waiting_time": round(
            float(np.mean([p["waiting_time"] for p in schedule])), 2
        ),
        "avg_turnaround_time": round(
            float(np.mean([p["turnaround_time"] for p in schedule])), 2
        ),
        "throughput": round(len(schedule) / total_time, 2) if total_time > 0 else 0.0,
        "cpu_utilization": round(cpu_busy_time / total_time, 2) if total_time > 0 else 0.0,
    }


def compute_priority(process, current_time, aging_factor=DEFAULT_AGING_FACTOR):
    """
    Lower score = higher scheduling priority.
    As a process waits longer in the ready queue, aging reduces its score
    so long-waiting processes do not starve.
    """
    wait_time = max(current_time - process.arrival_time, 0.0)
    base_score = (
        ALPHA * process.predicted_burst_time +
        GAMMA * process.arrival_time
    )
    aging_reduction = max(aging_factor, 0.0) * wait_time
    return wait_time, base_score - aging_reduction


def run_priority_scheduler(process_list, aging_factor=DEFAULT_AGING_FACTOR):
    """
    Priority-Based Scheduler with ML-predicted burst time and dynamic aging.
    """
    aging_factor = float(aging_factor if aging_factor is not None else DEFAULT_AGING_FACTOR)
    processes = []

    for p in process_list:
        proc = Process(
            pid=p["pid"],
            arrival_time=float(p["arrival_time"]),
            features=p["features"]
        )
        proc.predicted_burst_time = float(predict_burst_time(p["features"]))
        processes.append(proc)

    current_time = 0.0
    completed_processes = []
    remaining = processes.copy()

    while remaining:
        arrived = [p for p in remaining if p.arrival_time <= current_time]
        if not arrived:
            current_time = min(p.arrival_time for p in remaining)
            arrived = [p for p in remaining if p.arrival_time <= current_time]

        for p in arrived:
            wait_time, eff_prio = compute_priority(p, current_time, aging_factor)
            p.age = wait_time
            p.effective_priority = eff_prio

        arrived.sort(key=lambda p: (p.effective_priority, p.arrival_time, p.pid))
        chosen = arrived[0]
        remaining.remove(chosen)

        start_time = max(current_time, chosen.arrival_time)
        finish_time = start_time + chosen.predicted_burst_time
        wait = start_time - chosen.arrival_time
        tat = finish_time - chosen.arrival_time

        chosen.waiting_time = wait
        chosen.turnaround_time = tat
        chosen.completion_time = finish_time

        completed_processes.append({
            "pid": chosen.pid,
            "arrival_time": round(chosen.arrival_time, 2),
            "burst_time": round(chosen.predicted_burst_time, 2),
            "start_time": round(start_time, 2),
            "completion_time": round(finish_time, 2),
            "waiting_time": round(wait, 2),
            "turnaround_time": round(tat, 2),
            "age_at_dispatch": round(chosen.age, 2),
            "effective_priority": round(chosen.effective_priority, 2),
        })

        current_time = finish_time

    metrics = compute_metrics(completed_processes)

    return {
        "schedule": completed_processes,
        "aging_factor": aging_factor,
        **metrics
    }