import numpy as np
from .process import Process
from models.ml_burst import predict_burst_time


def run_ml_scheduler(process_list):
    """
    ML-based scheduler (NO RL)
    Uses Random Forest predicted burst times + SJF logic

    RETURNS SAME FORMAT AS run_rl_scheduler
    """

    processes = []
    
    for p in process_list:
        proc = Process(
            pid=p["pid"],
            arrival_time=p["arrival_time"],
            features=p["features"]
        )
        proc.predicted_burst_time = predict_burst_time(p["features"])
        processes.append(proc)

    processes.sort(
        key=lambda p: (p.predicted_burst_time, p.arrival_time)
    )

    current_time = 0
    completed_processes = []

    for p in processes:
        if current_time < p.arrival_time:
            current_time = p.arrival_time

        p.waiting_time = current_time - p.arrival_time
        p.execution_time = p.predicted_burst_time
        p.completion_time = current_time + p.execution_time
        p.turnaround_time = p.completion_time - p.arrival_time

        completed_processes.append(p)
        current_time = p.completion_time

    total_time = max(current_time, 1)

    return {
        "schedule": [
            {
                "pid": p.pid,
                "arrival_time": p.arrival_time,
                "burst_time": round(p.predicted_burst_time, 2),
                "completion_time": round(p.completion_time, 2),
                "waiting_time": round(p.waiting_time, 2),
                "turnaround_time": round(p.turnaround_time, 2),
            }
            for p in completed_processes
        ],
        "avg_waiting_time": round(
            np.mean([p.waiting_time for p in completed_processes]), 2
        ),
        "avg_turnaround_time": round(
            np.mean([p.turnaround_time for p in completed_processes]), 2
        ),
        "throughput": round(
            len(completed_processes) / total_time, 2
        ),
    }
