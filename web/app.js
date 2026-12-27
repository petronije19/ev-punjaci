import { countMessage, popupFor, valueLabel } from "./charger-view.js";

const API_URL = new URLSearchParams(location.search).get("api");
const SERBIA_CENTER = [44.0165, 21.0059];
const status = document.querySelector("#status");
const resultTitle = document.querySelector("#result-title");
const resultCount = document.querySelector("#result-count");
const form = document.querySelector("#search");
let latestRequest = 0;

function setStatus(message, state) {
  status.textContent = message;
  status.dataset.state = state;
  document.querySelector("#map").setAttribute("aria-busy", state === "loading");
}

if (!window.L) {
  resultCount.textContent = "Mapa nije dostupna";
  setStatus("Mapa nije učitana. Proverite internet vezu i osvežite stranicu.", "error");
} else {
  const map = L.map("map", { scrollWheelZoom: false }).setView(SERBIA_CENTER, 7);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    maxZoom: 19,
  }).addTo(map);
  const markers = L.featureGroup().addTo(map);

  function showChargers(data) {
    markers.clearLayers();
    for (const charger of data.chargers) {
      const symbol = document.createElement("span");
      symbol.className = "pin-symbol";
      symbol.textContent = "ϟ";
      const icon = L.divIcon({
        className: "charger-pin", html: symbol,
        iconSize: [32, 38], iconAnchor: [16, 38], popupAnchor: [0, -35],
      });
      const marker = L.marker([charger.latitude, charger.longitude], {
        icon, title: valueLabel(charger.title), keyboard: true,
      }).bindPopup(popupFor(charger), { maxWidth: 310, minWidth: 220 });
      marker.addTo(markers);
      const element = marker.getElement();
      element.dataset.chargerId = charger.chargerId;
      // Handle button keys directly instead of relying on legacy keypress.
      element.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          marker.openPopup();
        }
      });
      element.setAttribute("aria-label", `Detalji punjača: ${valueLabel(charger.title)}`);
    }
    if (markers.getLayers().length) {
      map.fitBounds(markers.getBounds(), { padding: [45, 45], maxZoom: 13 });
    } else {
      map.setView(SERBIA_CENTER, 7);
    }
    resultTitle.textContent = `Rezultati za: ${data.townLabel}`;
    resultCount.textContent = countMessage(data.chargers.length);
    setStatus(
      data.chargers.length
        ? "Lokacije su na mapi. Izaberite marker za detalje."
        : "Nema rezultata za ovaj grad. Pokušajte sa drugim nazivom.",
      data.chargers.length ? "success" : "empty",
    );
  }

  async function loadChargers(town) {
    const request = ++latestRequest;
    setStatus("Učitavanje punjača…", "loading");
    try {
      if (!API_URL) throw new Error("Missing local API configuration");
      const url = new URL(`${API_URL.replace(/\/$/, "")}/chargers`);
      url.searchParams.set("town", town);
      const response = await fetch(url, { cache: "no-store" });
      const data = await response.json();
      // Check after both awaits: an older response body can also arrive late.
      if (request !== latestRequest) return;
      if (!response.ok) {
        markers.clearLayers();
        resultTitle.textContent = "Proverite naziv grada";
        resultCount.textContent = countMessage(0);
        setStatus(
          response.status === 400 && typeof data.message === "string"
            ? data.message
            : "Nije moguće učitati punjače. Pokušajte ponovo.",
          "error",
        );
        return;
      }
      if (!Array.isArray(data.chargers) || typeof data.townLabel !== "string") {
        throw new Error("Invalid API response");
      }
      showChargers(data);
    } catch {
      if (request !== latestRequest) return;
      markers.clearLayers();
      resultTitle.textContent = "Pretraga nije uspela";
      resultCount.textContent = countMessage(0);
      setStatus("Nije moguće učitati punjače. Proverite vezu i pokušajte ponovo.", "error");
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    loadChargers(document.querySelector("#town").value);
  });
  document.querySelector("#town").addEventListener("keydown", (event) => {
    // Keep Enter explicit for keyboard and assistive input; do not submit IME.
    if (event.key === "Enter" && !event.isComposing) {
      event.preventDefault();
      form.requestSubmit();
    }
  });
  loadChargers(document.querySelector("#town").value);
}
