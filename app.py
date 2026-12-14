from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import logging
import psutil
import copy

from scheduler.priority_scheduler import run_priority_scheduler

from scheduler.traditional import (
    fcfs_scheduler,
    sjf_scheduler,
    round_robin_scheduler
)
from models.ml_burst import predict_burst_time

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.DEBUG)

FEATURES = [
    "io_write_bytes",
    "num_ctx_switches_voluntary",
    "cpu_percent",
    "io_read_bytes",
    "io_read_count",
    "io_write_count",
]


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/live-processes", methods=["GET"])
def live_processes():
    """
    Snapshot active OS processes using psutil and map them to the
    6 model features + relative arrival_time.
    """
    try:
        limit = int(request.args.get("limit", 10))
    except ValueError:
        limit = 10
    limit = max(1, min(limit, 30))

    raw_rows = []
    now_ts = psutil.Process().create_time()

    for proc in psutil.process_iter(
        attrs=["pid", "name", "create_time", "cpu_percent", "num_ctx_switches", "io_counters"]
    ):
        try:
            info = proc.info
            pid = info.get("pid")
            if pid in (0, 4):
                continue

            io = info.get("io_counters")
            ctx = info.get("num_ctx_switches")
            create_ts = info.get("create_time") or now_ts

            io_write_bytes = float(getattr(io, "write_bytes", 0) or 0)
            io_read_bytes = float(getattr(io, "read_bytes", 0) or 0)
            io_read_count = float(getattr(io, "read_count", 0) or 0)
            io_write_count = float(getattr(io, "write_count", 0) or 0)
            voluntary_ctx = float(getattr(ctx, "voluntary", 0) or 0)
            cpu_pct = float(info.get("cpu_percent") or 0.0)

            raw_rows.append({
                "pid": f"P{pid}",
                "proc_name": info.get("name") or f"proc_{pid}",
                "create_ts": float(create_ts),
                "io_write_bytes": io_write_bytes,
                "num_ctx_switches_voluntary": voluntary_ctx,
                "cpu_percent": round(cpu_pct, 2),
                "io_read_bytes": io_read_bytes,
                "io_read_count": io_read_count,
                "io_write_count": io_write_count,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    # Prefer processes with measurable activity or recent creation, capped by limit
    raw_rows.sort(
        key=lambda r: (r["cpu_percent"], r["io_read_count"] + r["io_write_count"], r["create_ts"]),
        reverse=True,
    )
    selected = raw_rows[:limit]

    if not selected:
        return jsonify({"processes": []})

    min_create = min(r["create_ts"] for r in selected)
    processes = []
    for idx, r in enumerate(selected):
        rel_arrival = round(max(0.0, r["create_ts"] - min_create), 2)
        processes.append({
            "pid": r["pid"],
            "arrival_time": rel_arrival if rel_arrival > 0 else float(idx),
            "io_write_bytes": r["io_write_bytes"],
            "num_ctx_switches_voluntary": r["num_ctx_switches_voluntary"],
            "cpu_percent": r["cpu_percent"],
            "io_read_bytes": r["io_read_bytes"],
            "io_read_count": r["io_read_count"],
            "io_write_count": r["io_write_count"],
        })

    return jsonify({"processes": processes})

@app.route("/api/compare-all", methods=["POST"])
def compare_all():
    """
    Run FCFS, SJF, Round Robin, AI Priority (No Aging), and AI Priority (With Aging)
    on the exact same process list for side-by-side dashboard comparison.
    """
    try:
        data = request.get_json(force=True)
        processes = data.get("processes", [])
        quantum = float(data.get("quantum", 4) or 4)
        aging_factor = float(data.get("aging_factor", 0.3) or 0.3)

        if not processes:
            return jsonify({"error": "No processes provided"}), 400

        base_processes = []
        has_features = all(f in processes[0] for f in FEATURES)

        for i, p in enumerate(processes):
            proc_copy = copy.deepcopy(p)
            proc_copy.setdefault("pid", f"P{i+1}")
            proc_copy["arrival_time"] = float(proc_copy.get("arrival_time", 0))

            if has_features:
                feats = [float(proc_copy[f]) for f in FEATURES]
                pred_bt = float(predict_burst_time(feats))
                proc_copy["burst_time"] = pred_bt
                proc_copy["predicted_burst_time"] = pred_bt
            else:
                bt = float(proc_copy.get("burst_time", 1))
                proc_copy["burst_time"] = bt
                proc_copy["predicted_burst_time"] = bt

            base_processes.append(proc_copy)

        fcfs_res = fcfs_scheduler(copy.deepcopy(base_processes))
        sjf_res = sjf_scheduler(copy.deepcopy(base_processes))
        rr_res = round_robin_scheduler(copy.deepcopy(base_processes), quantum)

        comparisons = [
            {"algorithm": "FCFS", **fcfs_res},
            {"algorithm": "SJF", **sjf_res},
            {"algorithm": f"Round Robin (Q={int(quantum) if quantum.is_integer() else quantum})", **rr_res},
        ]

        if has_features:
            formatted = [
                {
                    "pid": p["pid"],
                    "arrival_time": p["arrival_time"],
                    "features": [float(p[f]) for f in FEATURES],
                }
                for p in base_processes
            ]
            ai_no_aging = run_priority_scheduler(formatted, aging_factor=0.0)
            ai_with_aging = run_priority_scheduler(formatted, aging_factor=aging_factor)
            comparisons.append({"algorithm": "AI Priority (No Aging)", **ai_no_aging})
            comparisons.append({"algorithm": f"AI Priority (Aging={aging_factor})", **ai_with_aging})

        return jsonify({"comparisons": comparisons})

    except Exception as e:
        app.logger.exception("Comparison error")
        return jsonify({"error": str(e)}), 500

@app.route("/run_scheduler", methods=["POST"])
def run_scheduler():
    try:
        data = request.get_json(force=True)
        processes = data.get("processes", [])
        algorithm = data.get("algorithm")
        quantum = data.get("quantum", 4)
        aging_factor = data.get("aging_factor", 0.3)

        if not processes:
            return jsonify({"error": "No processes provided"}), 400

        for i, p in enumerate(processes):
            p.setdefault("pid", f"P{i+1}")

        # -----------------------
        # Traditional Scheduling
        # -----------------------
        if algorithm in {"fcfs", "sjf", "round_robin"}:
            for p in processes:
                if "burst_time" not in p:
                    return jsonify({"error": "burst_time missing"}), 400
                p["predicted_burst_time"] = p["burst_time"]

            if algorithm == "fcfs":
                result = fcfs_scheduler(processes)
            elif algorithm == "sjf":
                result = sjf_scheduler(processes)
            else:
                result = round_robin_scheduler(processes, quantum)

        # -----------------------
        # AI Scheduling (ML Priority + Aging)
        # -----------------------
        elif algorithm == "rl":
            for p in processes:
                for f in FEATURES:
                    if f not in p:
                        return jsonify({"error": f"Missing feature {f}"}), 400

                features = [p[f] for f in FEATURES]
                p["predicted_burst_time"] = predict_burst_time(features)

            formatted = [
                {
                    "pid": p["pid"],
                    "arrival_time": p["arrival_time"],
                    "features": [p[f] for f in FEATURES],
                }
                for p in processes
            ]

            result = run_priority_scheduler(formatted, aging_factor=aging_factor)

        else:
            return jsonify({"error": "Unknown algorithm"}), 400

        print(result)
        return jsonify(result)

    except Exception as e:
        app.logger.exception("Scheduler error")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)