const LABEL_MAP_DASH = {
  seat_comfort: "Seat Comfort", food: "Food & Drink", wifi: "WiFi",
  cleanliness: "Cleanliness", boarding: "Boarding", baggage: "Baggage",
  leg_room: "Leg Room", entertainment: "Entertainment", online_support: "Online Support",
  flight_distance: "Flight Distance (mi)", departure_delay: "Departure Delay (min)",
  arrival_delay: "Arrival Delay (min)",
};

document.addEventListener("DOMContentLoaded", async () => {
  try {
    const stats = await SkyRateAPI.dashboardStats();
    populateDashboard(stats);
  } catch (err) {
    document.querySelector("main").innerHTML =
      `<div class="card"><h2>Could not load dashboard</h2><p class="muted">${err.message}. Is the backend running at this address?</p></div>`;
  }
});

function populateDashboard(stats) {
  const total = stats.total_predictions;
  document.getElementById("stat-total").textContent = total;
  document.getElementById("stat-acc-rf").textContent = `${(stats.accuracies.rf * 100).toFixed(1)}%`;

  const bestModel = Object.entries(stats.accuracies).sort((a, b) => b[1] - a[1])[0];
  document.getElementById("stat-acc-best").textContent =
    `${bestModel[0].toUpperCase()} (${(bestModel[1] * 100).toFixed(1)}%)`;

  // Pie: use live distribution if we have predictions, otherwise fall back
  // to the training dataset's distribution so the chart isn't empty.
  const hasLive = total > 0;
  const pieData = hasLive ? stats.distribution : stats.dataset_distribution;
  document.getElementById("pie-subtitle").textContent = hasLive
    ? "Live predictions logged so far."
    : "No live predictions yet — showing the training dataset's distribution.";
  renderPieChart("pie-canvas", pieData);

  renderBarChart("bar-canvas", stats.rating_feature_importance);

  renderConfusionMatrix("cm-container", stats.confusion_matrix, stats.confusion_matrix_labels);

  const legend = document.getElementById("accuracy-legend");
  legend.innerHTML = Object.entries(stats.accuracies)
    .map(([name, acc]) => `<div><strong>${name.toUpperCase()}</strong>: ${(acc * 100).toFixed(2)}% accuracy</div>`)
    .join("");

  const tbody = document.getElementById("averages-body");
  tbody.innerHTML = Object.entries(stats.dataset_averages)
    .map(([k, v]) => `<tr><td>${LABEL_MAP_DASH[k] || k}</td><td>${v}</td></tr>`)
    .join("");
}
