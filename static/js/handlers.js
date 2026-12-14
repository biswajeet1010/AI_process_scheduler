// static/js/handlers.js

import { state } from "./state.js";
import {
    renderTable,
    renderOutput,
    renderComparisonCharts,
    renderBasicComparisonCharts,
} from "./ui.js";
import { runScheduler, fetchLiveProcesses, compareAllAlgorithms } from "./api.js";

export function updateField(caseType, index, field, value) {
    state[caseType].processes[index][field] = Number(value);
}

export function addProcess(caseType) {
    if (caseType === "case1") {
        state.case1.processes.push({
            arrival_time: 0,
            burst_time: 1,
        });
    } else {
        state.case2.processes.push({
            arrival_time: 0,
            io_write_bytes: 0,
            num_ctx_switches_voluntary: 0,
            cpu_percent: 0,
            io_read_bytes: 0,
            io_read_count: 0,
            io_write_count: 0,
        });
    }

    renderTable(caseType);
}

export function deleteLast(caseType) {
    state[caseType].processes.pop();
    renderTable(caseType);
}

export function clearAll(caseType) {
    state[caseType].processes = [];
    renderTable(caseType);
}

export async function loadLiveProcesses(limit = 8) {
    try {
        const data = await fetchLiveProcesses(limit);
        if (!data.processes || !data.processes.length) {
            alert("No accessible live processes returned");
            return;
        }
        state.case2.processes = data.processes;
        renderTable("case2");
    } catch (err) {
        console.error(err);
        alert("Failed to fetch live processes from psutil");
    }
}

export async function submitScheduler(caseId) {
    let algorithm;
    let quantum = null;
    let agingFactor = 0.3;

    if (caseId === "case1") {
        algorithm = document.getElementById("algorithm-case1").value;

        if (algorithm === "round_robin") {
            quantum = Number(
                document.getElementById("quantum-case1").value
            );
        }
    }

    if (caseId === "case2") {
        algorithm = "rl";
        const agingEl = document.getElementById("aging-factor-case2");
        agingFactor = agingEl ? Number(agingEl.value) : 0.3;
        state.case2.agingFactor = agingFactor;
    }

    const processes = state[caseId].processes;

    if (!processes.length) {
        alert("Please add at least one process");
        return;
    }

    const result = await runScheduler(processes, algorithm, quantum, agingFactor);
    console.log("Scheduler result:", result);
    renderOutput(caseId, result);
}

export async function runComparisonDashboard() {
    const processes = state.case2.processes;
    if (!processes.length) {
        alert("Please add or fetch live processes first");
        return;
    }

    const agingEl = document.getElementById("aging-factor-case2");
    const agingFactor = agingEl ? Number(agingEl.value) : 0.3;
    state.case2.agingFactor = agingFactor;

    try {
        const data = await compareAllAlgorithms(processes, 4, agingFactor);
        if (data.error) {
            alert(data.error);
            return;
        }
        renderComparisonCharts(data.comparisons);
    } catch (err) {
        console.error(err);
        alert("Failed to generate comparison dashboard");
    }
}

export async function runBasicComparisonDashboard() {
    const processes = state.case1.processes;
    if (!processes.length) {
        alert("Please add at least one process in Basic Scheduler");
        return;
    }

    const quantumEl = document.getElementById("quantum-case1");
    const quantum = quantumEl ? Number(quantumEl.value) || 4 : 4;

    try {
        const data = await compareAllAlgorithms(processes, quantum, 0.3);
        if (data.error) {
            alert(data.error);
            return;
        }
        const basicOnly = (data.comparisons || []).filter(
            c => !c.algorithm.startsWith("AI Priority")
        );
        renderBasicComparisonCharts(basicOnly);
    } catch (err) {
        console.error(err);
        alert("Failed to generate basic scheduler comparison");
    }
}

export function handleAlgorithmChange(caseType) {
    if (caseType !== "case1") return;

    const algorithm = document.getElementById("algorithm-case1").value;
    const quantumDiv = document.getElementById("quantum-div-case1");

    if (algorithm === "round_robin") {
        quantumDiv.style.display = "block";
    } else {
        quantumDiv.style.display = "none";
    }
}