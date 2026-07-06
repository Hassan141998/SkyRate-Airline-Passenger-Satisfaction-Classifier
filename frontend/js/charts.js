// Pie chart (satisfaction distribution), bar chart (feature importance),
// and confusion matrix heatmap. All rendered with Chart.js except the
// confusion matrix, which is a plain HTML table heatmap.

let _pieChartInstance = null;
let _barChartInstance = null;

const RESULT_COLORS = {
  Satisfied: "#2ecc71",
  Neutral: "#ffc300",
  Dissatisfied: "#ff4136",
};

function renderPieChart(canvasId, distribution) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;
  const labels = Object.keys(distribution);
  const values = Object.values(distribution);

  if (_pieChartInstance) _pieChartInstance.destroy();
  _pieChartInstance = new Chart(ctx, {
    type: "pie",
    data: {
      labels,
      datasets: [
        {
          data: values,
          backgroundColor: labels.map((l) => RESULT_COLORS[l] || "#999"),
          borderColor: "#fff",
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: "bottom", labels: { font: { family: "'Source Sans Pro', sans-serif" } } },
      },
    },
  });
}

const BAR_LABEL_MAP = {
  seat_comfort: "Seat Comfort",
  food: "Food & Drink",
  wifi: "WiFi",
  cleanliness: "Cleanliness",
  boarding: "Boarding",
  baggage: "Baggage",
  leg_room: "Leg Room",
  entertainment: "Entertainment",
  online_support: "Online Support",
};

function renderBarChart(canvasId, importanceMap) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const entries = Object.entries(importanceMap).sort((a, b) => b[1] - a[1]);
  const labels = entries.map(([k]) => BAR_LABEL_MAP[k] || k);
  const values = entries.map(([, v]) => Math.round(v * 1000) / 10); // as %

  if (_barChartInstance) _barChartInstance.destroy();
  _barChartInstance = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "Importance (%)",
          data: values,
          backgroundColor: "#001f3f",
          hoverBackgroundColor: "#ffc300",
          borderRadius: 6,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { callback: (v) => v + "%" } },
      },
    },
  });
}

function renderConfusionMatrix(containerId, matrix, labels) {
  const container = document.getElementById(containerId);
  if (!container) return;

  const maxVal = Math.max(...matrix.flat());
  let html = '<table class="cm-table"><thead><tr><th></th>';
  labels.forEach((l) => (html += `<th>Predicted<br>${l}</th>`));
  html += "</tr></thead><tbody>";

  matrix.forEach((row, i) => {
    html += `<tr><th>Actual<br>${labels[i]}</th>`;
    row.forEach((val, j) => {
      const intensity = maxVal ? val / maxVal : 0;
      const bg = `rgba(0, 31, 63, ${0.08 + intensity * 0.55})`;
      const color = intensity > 0.5 ? "#fff" : "#001f3f";
      const diagClass = i === j ? "diag" : "";
      html += `<td class="${diagClass}" style="background:${bg}; color:${color};">${val}</td>`;
    });
    html += "</tr>";
  });
  html += "</tbody></table>";
  container.innerHTML = html;
}
