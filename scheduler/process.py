class Process:
    def __init__(self, pid, arrival_time, features):
        self.pid = pid
        self.arrival_time = arrival_time
        self.features = features

        self.waiting_time = 0
        self.execution_time = 0
        self.predicted_burst_time = 0.0
        self.completion_time = None
        self.turnaround_time = None
        self.turnaround_time = None
        self.age = 0.0
        self.effective_priority = 0.0
