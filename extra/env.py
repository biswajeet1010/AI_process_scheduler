import gymnasium as gym
import numpy as np
import pandas as pd
import joblib
import os
from gymnasium import spaces
from .process import Process

class ProcessSchedulingEnv(gym.Env):
    """
    Gymnasium-compatible RL environment.
    training=True  → generates random workloads
    training=False → expects external process injection
    """

    def __init__(self, training=False):
        super().__init__()
        self.training = training

        # ---------------- Paths ----------------
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        MODEL_DIR = os.path.join(BASE_DIR, "models")

        self.burst_predictor = joblib.load(
            os.path.join(MODEL_DIR, "burst_time_predictor.joblib")
        )
        self.scaler = joblib.load(
            os.path.join(MODEL_DIR, "feature_scaler.joblib")
        )

        self.FEATURE_NAMES = [
            'io_write_bytes',
            'num_ctx_switches_voluntary',
            'cpu_percent',
            'io_read_bytes',
            'io_read_count',
            'io_write_count'
        ]

        # ---------------- Spaces ----------------
        self.action_space = spaces.Discrete(2)
        self.observation_space = spaces.Box(
            low=0,
            high=100,
            shape=(4,),
            dtype=np.float32
        )

        # ---------------- Parameters ----------------
        self.TIME_QUANTUM = 4
        self.LONG_WAIT_THRESHOLD = 50

        self.COMPLETION_REWARD = 5.0
        self.SWITCH_PENALTY = -0.5
        self.WAIT_PENALTY = -0.1

        self.reset()

    # ---------- ML Burst Prediction ----------
    def predict_burst_time(self, features):
        df = pd.DataFrame([features], columns=self.FEATURE_NAMES)
        scaled = self.scaler.transform(df)
        return float(self.burst_predictor.predict(scaled)[0])

    # ---------- State ----------
    def get_state(self):
        if not self.running_process:
            return np.zeros(4, dtype=np.float32)

        progress = (
            self.running_process.execution_time /
            max(1, self.running_process.predicted_burst_time)
        )

        return np.array([
            min(100, self.running_process.predicted_burst_time),
            min(100, self.running_process.waiting_time),
            min(20, len(self.ready_queue)),
            min(100, progress * 100)
        ], dtype=np.float32)

    # ---------- Step (Gymnasium API) ----------
    def step(self, action):
        reward = 0.0

        if action == 1 and self.ready_queue:
            if self.running_process:
                reward += self.SWITCH_PENALTY
                self.ready_queue.append(self.running_process)
            self.running_process = self.ready_queue.pop(0)

        if self.running_process:
            self.running_process.execution_time += 1
            if self.running_process.execution_time >= self.running_process.predicted_burst_time:
                self.running_process.completion_time = self.current_time + 1
                self.completed_processes.append(self.running_process)
                reward += self.COMPLETION_REWARD
                self.running_process = self.ready_queue.pop(0) if self.ready_queue else None

        for p in self.ready_queue:
            p.waiting_time += 1
            reward += self.WAIT_PENALTY

        self.current_time += 1

        terminated = not self.running_process and not self.ready_queue
        truncated = False

        return self.get_state(), reward, terminated, truncated, {}

    # ---------- Reset ----------
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)

        self.current_time = 0
        self.ready_queue = []
        self.running_process = None
        self.completed_processes = []

        if self.training:
            num_processes = np.random.randint(5, 15)
            for i in range(num_processes):
                features = [
                    np.random.randint(1000, 100000),
                    np.random.randint(10, 1000),
                    np.random.uniform(0, 100),
                    np.random.randint(1000, 100000),
                    np.random.randint(100, 1000),
                    np.random.randint(100, 1000)
                ]
                p = Process(i, 0, features)
                p.predicted_burst_time = self.predict_burst_time(features)
                self.ready_queue.append(p)

            self.running_process = self.ready_queue.pop(0)

        return self.get_state(), {}
