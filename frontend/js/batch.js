let selectedFile = null;
let lastResults = null;

const SAMPLE_CSV_HEADERS = [
  "customer_type", "travel_type", "travel_class", "flight_distance",
  "departure_delay", "arrival_delay", "seat_comfort", "food", "wifi",
  "cleanliness", "boarding", "baggage", "leg_room", "entertainment", "online_support",
];

const SAMPLE_CSV_ROWS = [
  ["Loyal Customer", "Business", "Business", 2100, 5, 0, 5, 4, 5, 5, 4, 5, 4, 5, 5],
  ["Disloyal Customer", "Personal", "Eco", 450, 60, 75, 2, 2, 1, 3, 2, 3, 2, 2, 2],
  ["Loyal Customer", "Personal", "Eco Plus", 1300, 0, 10, 4, 3, 3, 4, 4, 4, 3, 3, 4],
];

document.addEventListener("DOMContentLoaded", () => {
  const uploadZone = document.getElementById("upload-zone");
  const fileInput = document.getElementById("file-input");
  const submitBtn = document.getElementById("batch-submit-btn");
  const errorEl = document.getElementById("batch-error");

  uploadZone.addEventListener("click", () => fileInput.click());
  uploadZone.addEventListener("dragover", (e) => { e.preventDefault(); uploadZone.classList.add("dragover"); });
  uploadZone.addEventListener("dragleave", () => uploadZone.classList.remove("dragover"));
  uploadZone.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadZone.classList.remove("dragover");
    if (e.dataTransfer.files.length) handleFile(e.dataTransfer.files[0]);
  });
  fileInput.addEventListener("change", (e) => {
    if (e.target.files.length) handleFile(e.target.files[0]);
  });

  function handleFile(file) {
    if (!file.name.toLowerCase().endsWith(".csv")) {
      showError("Please select a .csv file.");
      return;
    }
    selectedFile = file;
    document.getElementById("file-name-display").textContent = `Selected: ${file.name}`;
    submitBtn.disabled = false;
    errorEl.classList.add("hidden");
  }

  submitBtn.addEventListener("click", async () => {
    if (!selectedFile) return;
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner"></span> Processing…';
    errorEl.classList.add("hidden");

    const modelChoice = document.getElementById("batch-model-choice").value;
    try {
      const data = await SkyRateAPI.batchPredict(selectedFile, modelChoice);
      lastResults = data;
      renderBatchResults(data);
    } catch (err) {
      showError(err.message || "Batch prediction failed.");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Run Batch Prediction";
    }
  });

  document.getElementById("sample-csv-link").addEventListener("click", (e) => {
    e.preventDefault();
    const csv = [SAMPLE_CSV_HEADERS.join(","), ...SAMPLE_CSV_ROWS.map((r) => r.join(","))].join("\n");
    downloadCSV(csv, "skyrate_sample_batch.csv");
  });

  document.getElementById("download-results-btn").addEventListener("click", () => {
    if (!lastResults) return;
    const rows = lastResults.results;
    const headers = Object.keys(rows[0]);
    const csv = [
      headers.join(","),
      ...rows.map((row) => headers.map((h) => row[h]).join(",")),
    ].join("\n");
    downloadCSV(csv, "skyrate_batch_results.csv");
  });

  function showError(msg) {
    errorEl.textContent = msg;
    errorEl.classList.remove("hidden");
  }
});

function downloadCSV(csvString, filename) {
  const blob = new Blob([csvString], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function renderBatchResults(data) {
  document.getElementById("batch-summary-card").classList.remove("hidden");
  const summaryStats = document.getElementById("batch-summary-stats");
  summaryStats.innerHTML = `
    <div class="stat-card"><div class="num">${data.row_count}</div><div class="lbl">Rows Processed</div></div>
    <div class="stat-card"><div class="num">${data.summary.Satisfied || 0}</div><div class="lbl">Satisfied</div></div>
    <div class="stat-card"><div class="num">${data.summary.Dissatisfied || 0}</div><div class="lbl">Dissatisfied</div></div>
  `;

  document.getElementById("batch-results-card").classList.remove("hidden");
  const rows = data.results;
  const headers = Object.keys(rows[0]);

  document.getElementById("batch-results-head").innerHTML =
    `<tr>${headers.map((h) => `<th>${h}</th>`).join("")}</tr>`;

  document.getElementById("batch-results-body").innerHTML = rows
    .map((row) => {
      const cells = headers
        .map((h) => {
          if (h === "result") return `<td><span class="badge ${row[h]}">${row[h]}</span></td>`;
          return `<td>${row[h]}</td>`;
        })
        .join("");
      return `<tr>${cells}</tr>`;
    })
    .join("");

  document.getElementById("batch-results-card").scrollIntoView({ behavior: "smooth" });
}
