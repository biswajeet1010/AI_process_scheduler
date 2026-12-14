// static/js/main.js

import {
    updateField,
    handleAlgorithmChange,
    addProcess,
    deleteLast,
    clearAll,
    submitScheduler,
    loadLiveProcesses,
    runComparisonDashboard,
    runBasicComparisonDashboard,
} from "./handlers.js";

window.addProcess = addProcess;
window.deleteLast = deleteLast;
window.clearAll = clearAll;
window.submitScheduler = submitScheduler;
window.updateField = updateField;
window.handleAlgorithmChange = handleAlgorithmChange;
window.loadLiveProcesses = loadLiveProcesses;
window.runComparisonDashboard = runComparisonDashboard;
window.runBasicComparisonDashboard = runBasicComparisonDashboard;

document
    .getElementById("scheduler-form-case1")
    .addEventListener("submit", e => {
        e.preventDefault();
        submitScheduler("case1");
    });

document
    .getElementById("scheduler-form-case2")
    .addEventListener("submit", e => {
        e.preventDefault();
        submitScheduler("case2");
    });

const liveBtn = document.getElementById("btn-live-processes");
if (liveBtn) {
    liveBtn.addEventListener("click", () => loadLiveProcesses(8));
}

const compareBtn = document.getElementById("btn-compare-all");
if (compareBtn) {
    compareBtn.addEventListener("click", () => runComparisonDashboard());
}

const compareCase1Btn = document.getElementById("btn-compare-case1");
if (compareCase1Btn) {
    compareCase1Btn.addEventListener("click", () => runBasicComparisonDashboard());
}

window.showCase = function (caseNumber) {
    document.getElementById("case1").style.display =
        caseNumber === 1 ? "block" : "none";

    document.getElementById("case2").style.display =
        caseNumber === 2 ? "block" : "none";

    const btn1 = document.getElementById("btn-case1");
    const btn2 = document.getElementById("btn-case2");

    if (caseNumber === 1) {
        btn1.classList.remove("btn-outline-primary");
        btn1.classList.add("btn-primary");

        btn2.classList.remove("btn-primary");
        btn2.classList.add("btn-outline-primary");
    } else {
        btn2.classList.remove("btn-outline-primary");
        btn2.classList.add("btn-primary");

        btn1.classList.remove("btn-primary");
        btn1.classList.add("btn-outline-primary");
    }
};

document.addEventListener("DOMContentLoaded", () => {
    window.showCase(1);
});