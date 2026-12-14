// static/js/ui.js
import { state } from "./state.js";

let timeChartInstance = null;
let efficiencyChartInstance = null;
let case1TimeChart = null;
let case1EfficiencyChart = null;

/* =====================
   TABLE RENDERING
===================== */
export function renderTable(caseType) {
    const tbody = document.getElementById(`process-body-${caseType}`);
    if (!tbody) return;

    tbody.innerHTML = "";

    state[caseType].processes.forEach((proc, index) => {
        const row = document.createElement("tr");
        const pidLabel = proc.pid || `P${index + 1}`;
        proc.pid = pidLabel;

        if (caseType === "case1") {
            row.innerHTML = `
                <td>${pidLabel}</td>
                <td>
                    <input type="number" class="form-control"
                        value="${proc.arrival_time}"
                        oninput="updateField('${caseType}', ${index}, 'arrival_time', this.value)"
                    />
                </td>
                <td>
                    <input type="number" class="form-control"
                        value="${proc.burst_time}"
                        oninput="updateField('${caseType}', ${index}, 'burst_time', this.value)"
                    />
                </td>
            `;
        } else {
            row.innerHTML = `
                <td>${pidLabel}</td>
                <td><input type="number" class="form-control"
                    value="${proc.arrival_time}"
                    oninput="updateField('${caseType}', ${index}, 'arrival_time', this.value)"
                /></td>
                <td><input type="number" class="form-control"
                    value="${proc.io_write_bytes}"
                    oninput="updateField('${caseType}', ${index}, 'io_write_bytes', this.value)"
                /></td>
                <td><input type="number" class="form-control"
                    value="${proc.num_ctx_switches_voluntary}"
                    oninput="updateField('${caseType}', ${index}, 'num_ctx_switches_voluntary', this.value)"
                /></td>
                <td><input type="number" class="form-control"
                    value="${proc.cpu_percent}"
                    oninput="updateField('${caseType}', ${index}, 'cpu_percent', this.value)"
                /></td>
                <td><input type="number" class="form-control"
                    value="${proc.io_read_bytes}"
                    oninput="updateField('${caseType}', ${index}, 'io_read_bytes', this.value)"
                /></td>
                <td><input type="number" class="form-control"
                    value="${proc.io_read_count}"
                    oninput="updateField('${caseType}', ${index}, 'io_read_count', this.value)"
                /></td>
                <td><input type="number" class="form-control"
                    value="${proc.io_write_count}"
                    oninput="updateField('${caseType}', ${index}, 'io_write_count', this.value)"
                /></td>
            `;
        }

        tbody.appendChild(row);
    });
}

/* =====================
   OUTPUT RENDERING
===================== */
export function renderOutput(caseType, data) {
    const output = document.getElementById(`output-${caseType}`);

    if (!output) {
        console.error(`Output container not found: output-${caseType}`);
        return;
    }

    if (!data || !data.schedule) {
        output.innerHTML =
            "<p class='text-danger'>No output received</p>";
        return;
    }

    let html = `
        <h4 class="mt-4">📊 Scheduling Output</h4>

        <table class="table table-bordered table-sm">
            <thead class="table-dark">
                <tr>
                    <th>PID</th>
                    <th>AT</th>
                    <th>BT</th>
                    <th>CT</th>
                    <th>TAT</th>
                    <th>WT</th>
                </tr>
            </thead>
            <tbody>
    `;

    data.schedule.forEach(p => {
        html += `
            <tr>
                <td>${p.pid}</td>
                <td>${p.arrival_time}</td>
                <td>${Number(p.burst_time).toFixed(2)}</td>
                <td>${p.completion_time}</td>
                <td>${p.turnaround_time}</td>
                <td>${Number(p.waiting_time).toFixed(2)}</td>
            </tr>
        `;
    });

    html += `
            </tbody>
        </table>

        <p><b>Avg Waiting Time:</b> ${Number(data.avg_waiting_time).toFixed(2)}</p>
        <p><b>Avg Turnaround Time:</b> ${Number(data.avg_turnaround_time).toFixed(2)}</p>
        <p><b>CPU Utilization:</b> ${data.cpu_utilization}</p>
        <p><b>Throughput:</b> ${data.throughput}</p>
    `;

    output.innerHTML = html;
}

/* =====================
   CASE 2 COMPARISON CHARTS
===================== */
export function renderComparisonCharts(comparisons) {
    const dashboard = document.getElementById("comparison-dashboard");
    if (!dashboard || !comparisons || !comparisons.length) return;

    dashboard.style.display = "block";

    const labels = comparisons.map(c => c.algorithm);
    const avgWait = comparisons.map(c => Number(c.avg_waiting_time || 0));
    const avgTat = comparisons.map(c => Number(c.avg_turnaround_time || 0));
    const cpuUtil = comparisons.map(c => Number(c.cpu_utilization || 0));
    const throughput = comparisons.map(c => Number(c.throughput || 0));

    if (timeChartInstance) timeChartInstance.destroy();
    if (efficiencyChartInstance) efficiencyChartInstance.destroy();

    const timeCtx = document.getElementById("timeComparisonChart").getContext("2d");
    timeChartInstance = new Chart(timeCtx, {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label: "Avg Waiting Time",
                    data: avgWait,
                    backgroundColor: "rgba(13, 110, 253, 0.75)",
                },
                {
                    label: "Avg Turnaround Time",
                    data: avgTat,
                    backgroundColor: "rgba(25, 135, 84, 0.75)",
                },
            ],
        },
        options: {
            responsive: true,
            scales: { y: { beginAtZero: true } },
        },
    });

    const effCtx = document.getElementById("efficiencyComparisonChart").getContext("2d");
    efficiencyChartInstance = new Chart(effCtx, {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label: "CPU Utilization",
                    data: cpuUtil,
                    backgroundColor: "rgba(255, 193, 7, 0.8)",
                },
                {
                    label: "Throughput",
                    data: throughput,
                    backgroundColor: "rgba(111, 66, 193, 0.75)",
                },
            ],
        },
        options: {
            responsive: true,
            scales: { y: { beginAtZero: true } },
        },
    });
}

/* =====================
   CASE 1 COMPARISON CHARTS
===================== */
export function renderBasicComparisonCharts(comparisons) {
    const dashboard = document.getElementById("comparison-dashboard-case1");
    if (!dashboard || !comparisons || !comparisons.length) return;

    dashboard.style.display = "block";

    const labels = comparisons.map(c => c.algorithm);
    const avgWait = comparisons.map(c => Number(c.avg_waiting_time || 0));
    const avgTat = comparisons.map(c => Number(c.avg_turnaround_time || 0));
    const cpuUtil = comparisons.map(c => Number(c.cpu_utilization || 0));
    const throughput = comparisons.map(c => Number(c.throughput || 0));

    if (case1TimeChart) case1TimeChart.destroy();
    if (case1EfficiencyChart) case1EfficiencyChart.destroy();

    const timeCtx = document.getElementById("case1TimeChart").getContext("2d");
    case1TimeChart = new Chart(timeCtx, {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label: "Avg Waiting Time",
                    data: avgWait,
                    backgroundColor: "rgba(13, 110, 253, 0.75)",
                },
                {
                    label: "Avg Turnaround Time",
                    data: avgTat,
                    backgroundColor: "rgba(25, 135, 84, 0.75)",
                },
            ],
        },
        options: {
            responsive: true,
            scales: { y: { beginAtZero: true } },
        },
    });

    const effCtx = document.getElementById("case1EfficiencyChart").getContext("2d");
    case1EfficiencyChart = new Chart(effCtx, {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label: "CPU Utilization",
                    data: cpuUtil,
                    backgroundColor: "rgba(255, 193, 7, 0.8)",
                },
                {
                    label: "Throughput",
                    data: throughput,
                    backgroundColor: "rgba(111, 66, 193, 0.75)",
                },
            ],
        },
        options: {
            responsive: true,
            scales: { y: { beginAtZero: true } },
        },
    });
}

/* =====================
   PID COLOR MAPPING
===================== */
function colorForPID(pid) {
    const colors = {
        P1: "#0d6efd",
        P2: "#198754",
        P3: "#dc3545",
        P4: "#ffc107",
        P5: "#6f42c1"
    };
    return colors[pid] || "#343a40";
}