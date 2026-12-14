import numpy as np
from collections import deque

def compute_metrics(schedule):
    cpu_busy_time = sum(p["burst_time"] for p in schedule)
    total_time = max(p["completion_time"] for p in schedule)

    return {
        "avg_waiting_time": round(
            np.mean([p["waiting_time"] for p in schedule]), 2
        ),
        "avg_turnaround_time": round(
            np.mean([p["turnaround_time"] for p in schedule]), 2
        ),
        "throughput": round(len(schedule) / total_time, 2),
        "cpu_utilization": round(cpu_busy_time / total_time, 2),
    }


def fcfs_scheduler(processes):

    # Sort by arrival time
    processes = sorted(processes, key=lambda p: p["arrival_time"])

    time = 0
    completed = []

    for p in processes:
        start = max(time, p["arrival_time"])
        finish = start + p["predicted_burst_time"]

        completed.append({
            "pid": p["pid"],
            "arrival_time": p["arrival_time"],
            "burst_time": p["predicted_burst_time"],
            "start_time": start,
            "completion_time": finish,
            "turnaround_time": finish - p["arrival_time"],
            "waiting_time": start - p["arrival_time"],
        })

        time = finish

    metrics = compute_metrics(completed)

    return {
        "schedule": completed,
        **metrics
    }

def sjf_scheduler(processes):
    time = 0
    completed = []
    ready = []
    remaining = sorted(processes, key=lambda p: p["arrival_time"])

    while remaining or ready:
        while remaining and remaining[0]["arrival_time"] <= time:
            ready.append(remaining.pop(0))

        if ready:
            ready.sort(key=lambda p: p["predicted_burst_time"])
            p = ready.pop(0)

            start = time
            finish = start + p["predicted_burst_time"]

            completed.append({
                "pid": p["pid"],
                "arrival_time": p["arrival_time"],
                "burst_time": p["predicted_burst_time"],
                "start_time": start,
                "completion_time": finish,
                "turnaround_time": finish - p["arrival_time"],
                "waiting_time": start - p["arrival_time"],
            })

            time = finish
        else:
            time = remaining[0]["arrival_time"]

    metrics = compute_metrics(completed)

    return {
        "schedule": completed,
        **metrics
    }


from collections import deque

def round_robin_scheduler(processes, quantum=4):
    processes = sorted(processes, key=lambda p: p["arrival_time"])
    remaining_time = {p["pid"]: p["predicted_burst_time"] for p in processes}

    queue = deque()
    time = 0
    i = 0
    completed = []
    execution_order = []

    while i < len(processes) or queue:
        while i < len(processes) and processes[i]["arrival_time"] <= time:
            queue.append(processes[i])
            i += 1

        if not queue:
            time = processes[i]["arrival_time"]
            continue

        p = queue.popleft()
        start = time
        run = min(quantum, remaining_time[p["pid"]])
        time += run
        remaining_time[p["pid"]] -= run

        execution_order.append({
            "pid": p["pid"],
            "start": start,
            "end": time
        })

        while i < len(processes) and processes[i]["arrival_time"] <= time:
            queue.append(processes[i])
            i += 1

        if remaining_time[p["pid"]] > 0:
            queue.append(p)
        else:
            completed.append({
                "pid": p["pid"],
                "arrival_time": p["arrival_time"],
                "burst_time": p["predicted_burst_time"],
                "completion_time": time,
                "turnaround_time": time - p["arrival_time"],
                "waiting_time": time - p["arrival_time"] - p["predicted_burst_time"],
            })

    metrics = compute_metrics(completed)

    return {
        "schedule": completed,
        "execution_order": execution_order,
        **metrics
    }
