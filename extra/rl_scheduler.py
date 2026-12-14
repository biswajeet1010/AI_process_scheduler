import numpy as np
from stable_baselines3 import PPO
from pathlib import Path
from .env import ProcessSchedulingEnv
from .process import Process

BACKEND_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BACKEND_DIR / "models" / "rl_scheduler_model.zip"

model = PPO.load(str(MODEL_PATH))

def run_rl_scheduler(process_list):
    env = ProcessSchedulingEnv(training=False)
    env.reset()

    env.ready_queue = []
    env.completed_processes = []
    env.running_process = None

    for p in process_list:
        proc = Process(
            pid=p["pid"],
            arrival_time=p["arrival_time"],
            features=p["features"]
        )
        proc.predicted_burst_time = env.predict_burst_time(p["features"])
        env.ready_queue.append(proc)

    if env.ready_queue:
        env.running_process = env.ready_queue.pop(0)

    state = env.get_state()
    done = False

    while not done:
        action, _ = model.predict(state, deterministic=True)
        state, _, done, _, _ = env.step(action)

    for p in env.completed_processes:
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = max(p.turnaround_time - p.predicted_burst_time, 0)

    total_time = max(env.current_time, 1)

    return {
        "schedule": [
            {
                "pid": p.pid,
                "arrival_time": p.arrival_time,
                "burst_time": round(p.predicted_burst_time, 2),
                "completion_time": p.completion_time,
                "waiting_time": round(p.waiting_time, 2),
                "turnaround_time": round(p.turnaround_time, 2),
            }
            for p in env.completed_processes
        ],
        "avg_waiting_time": round(np.mean([p.waiting_time for p in env.completed_processes]), 2),
        "avg_turnaround_time": round(np.mean([p.turnaround_time for p in env.completed_processes]), 2),
        "throughput": round(len(env.completed_processes) / total_time, 2),
    }
