// Radar / spider-web chart of the 9 service ratings vs the airline
// benchmark average, rendered with Chart.js (loaded via CDN in index.html).

let _radarChartInstance = null;

const LABEL_MAP = {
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

function renderRadarChart(canvasId, radarData, benchmarkData) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const labels = radarData.map((d) => LABEL_MAP[d.feature] || d.feature);
  const yourValues = radarData.map((d) => d.rating);
  const avgValues = benchmarkData.map((d) => d.average_score);

  if (_radarChartInstance) _radarChartInstance.destroy();

  _radarChartInstance = new Chart(ctx, {
    type: "radar",
    data: {
      labels,
      datasets: [
        {
          label: "Your Ratings",
          data: yourValues,
          backgroundColor: "rgba(255, 195, 0, 0.28)",
          borderColor: "#ffc300",
          pointBackgroundColor: "#ffc300",
          borderWidth: 2,
        },
        {
          label: "Airline Average",
          data: avgValues,
          backgroundColor: "rgba(0, 31, 63, 0.12)",
          borderColor: "#001f3f",
          pointBackgroundColor: "#001f3f",
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      scales: {
        r: {
          min: 0,
          max: 5,
          ticks: { stepSize: 1, backdropColor: "transparent" },
          pointLabels: { font: { size: 12, family: "'Source Sans Pro', sans-serif" } },
          grid: { color: "#e7ecf3" },
          angleLines: { color: "#e7ecf3" },
        },
      },
      plugins: {
        legend: { position: "bottom", labels: { font: { family: "'Source Sans Pro', sans-serif" } } },
      },
    },
  });
}
