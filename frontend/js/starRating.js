// Reusable 1-5 gold star rating component.
// Usage: createStarRating("wifi", "WiFi", 3) appends markup into
// #ratings-container and keeps window.ratingValues["wifi"] up to date.

window.ratingValues = window.ratingValues || {};

function createStarRating(fieldKey, displayLabel, initialValue = 3) {
  window.ratingValues[fieldKey] = initialValue;

  const wrapper = document.createElement("div");
  wrapper.className = "rating-item";
  wrapper.innerHTML = `
    <div class="rating-label">
      <span>${displayLabel}</span>
      <span class="val" id="val-${fieldKey}">${initialValue}/5</span>
    </div>
    <div class="stars" id="stars-${fieldKey}" data-field="${fieldKey}"></div>
  `;

  const starsEl = wrapper.querySelector(`#stars-${fieldKey}`);
  for (let i = 1; i <= 5; i++) {
    const star = document.createElement("span");
    star.className = "star" + (i <= initialValue ? " filled" : "");
    star.textContent = "★";
    star.dataset.value = i;
    star.addEventListener("click", () => setStarRating(fieldKey, i));
    starsEl.appendChild(star);
  }

  return wrapper;
}

function setStarRating(fieldKey, value) {
  window.ratingValues[fieldKey] = value;
  const starsEl = document.getElementById(`stars-${fieldKey}`);
  const valEl = document.getElementById(`val-${fieldKey}`);
  if (starsEl) {
    [...starsEl.children].forEach((star, idx) => {
      star.classList.toggle("filled", idx < value);
    });
  }
  if (valEl) valEl.textContent = `${value}/5`;
}

const RATING_FIELDS = [
  ["seat_comfort", "Seat Comfort"],
  ["food", "Food & Drink"],
  ["wifi", "WiFi"],
  ["cleanliness", "Cleanliness"],
  ["boarding", "Boarding Process"],
  ["baggage", "Baggage Handling"],
  ["leg_room", "Leg Room"],
  ["entertainment", "Entertainment"],
  ["online_support", "Online Support"],
];

function mountRatingSliders(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;
  RATING_FIELDS.forEach(([key, label]) => {
    container.appendChild(createStarRating(key, label, 3));
  });
}
