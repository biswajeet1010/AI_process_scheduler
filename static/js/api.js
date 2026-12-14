// static/js/api.js

export async function runScheduler(processes, algorithm, quantum = 4, agingFactor = 0.3) {
    const response = await fetch("/run_scheduler", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            processes,
            algorithm,
            quantum,
            aging_factor: agingFactor,
        }),
    });

    return response.json();
}

export async function fetchLiveProcesses(limit = 8) {
    const response = await fetch(`/api/live-processes?limit=${encodeURIComponent(limit)}`);
    if (!response.ok) {
        throw new Error(`Live process fetch failed (${response.status})`);
    }
    return response.json();
}

export async function compareAllAlgorithms(processes, quantum = 4, agingFactor = 0.3) {
    const response = await fetch("/api/compare-all", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            processes,
            quantum,
            aging_factor: agingFactor,
        }),
    });

    if (!response.ok) {
        throw new Error(`Comparison request failed (${response.status})`);
    }
    return response.json();
}