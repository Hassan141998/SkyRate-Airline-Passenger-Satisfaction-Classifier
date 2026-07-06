document.addEventListener("DOMContentLoaded", () => {
  mountRatingSliders("ratings-container");

  const form = document.getElementById("predict-form");
  const submitBtn = document.getElementById("submit-btn");
  const errorEl = document.getElementById("form-error");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorEl.classList.add("hidden");
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner"></span> Predicting…';

    const payload = {
      customer_type: document.getElementById("customer_type").value,
      travel_type: document.getElementById("travel_type").value,
      travel_class: document.getElementById("travel_class").value,
      flight_distance: Number(document.getElementById("flight_distance").value),
      departure_delay: Number(document.getElementById("departure_delay").value),
      arrival_delay: Number(document.getElementById("arrival_delay").value),
      model_choice: document.getElementById("model_choice").value,
      ...window.ratingValues,
    };

    try {
      const data = await SkyRateAPI.predict(payload);
      renderPredictionResult(data, payload);
    } catch (err) {
      errorEl.textContent = err.message || "Something went wrong. Is the backend running?";
      errorEl.classList.remove("hidden");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Predict Satisfaction";
    }
  });
});

const LABEL_MAP_MAIN = {
  seat_comfort: "Seat Comfort", food: "Food & Drink", wifi: "WiFi",
  cleanliness: "Cleanliness", boarding: "Boarding", baggage: "Baggage",
  leg_room: "Leg Room", entertainment: "Entertainment", online_support: "Online Support",
};

function renderPredictionResult(data, payload) {
  document.getElementById("placeholder-card").style.display = "none";

  // Boarding pass
  const bp = document.getElementById("boarding-pass");
  bp.classList.add("show");
  const resultEl = document.getElementById("bp-result");
  resultEl.textContent = data.result;
  resultEl.className = "bp-result " + data.result;
  document.getElementById("bp-confidence-num").textContent = `${data.confidence.toFixed(1)}%`;
  document.getElementById("bp-class").textContent = payload.travel_class;
  document.getElementById("bp-distance").textContent = `${payload.flight_distance} mi`;
  document.getElementById("bp-model").textContent = data.model_used.toUpperCase();

  // Probability bars
  const probContainer = document.getElementById("prob-bars");
  probContainer.innerHTML = "";
  Object.entries(data.probability)
    .sort((a, b) => b[1] - a[1])
    .forEach(([label, pct]) => {
      const row = document.createElement("div");
      row.className = "prob-bar-row";
      row.innerHTML = `
        <div class="prob-label"><span>${label}</span><span>${pct.toFixed(1)}%</span></div>
        <div class="prob-bar-bg"><div class="prob-bar-fill ${label}" style="width:${pct}%"></div></div>
      `;
      probContainer.appendChild(row);
    });

  // Radar chart
  document.getElementById("result-details").style.display = "block";
  renderRadarChart("radar-canvas", data.radar_data, data.benchmark_comparison);

  // Pain point callout
  const painName = LABEL_MAP_MAIN[data.pain_point.feature] || data.pain_point.feature;
  document.getElementById("pain-callout").innerHTML =
    `<strong>Biggest pain point:</strong> ${painName} (rated ${data.pain_point.rating}/5). ` +
    `This dimension is driving the model's prediction the most among your lower ratings.`;

  // Benchmark table
  const benchmarkCard = document.getElementById("benchmark-card");
  benchmarkCard.classList.remove("hidden");
  const tbody = document.getElementById("benchmark-body");
  tbody.innerHTML = "";
  data.benchmark_comparison.forEach((item) => {
    const gap = (item.your_score - item.average_score).toFixed(2);
    const gapColor = gap > 0 ? "#1c9d55" : gap < 0 ? "#c92b21" : "#5a7089";
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${LABEL_MAP_MAIN[item.feature] || item.feature}</td>
      <td>${item.your_score.toFixed ? item.your_score.toFixed(1) : item.your_score}</td>
      <td>${item.average_score}</td>
      <td style="color:${gapColor}; font-weight:700;">${gap > 0 ? "+" : ""}${gap}</td>
    `;
    tbody.appendChild(tr);
  });

  bp.scrollIntoView({ behavior: "smooth", block: "start" });
}
