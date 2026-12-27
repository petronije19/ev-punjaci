import { countMessage, popupFor, valueLabel, lightningIcon, detailsFor } from "./charger-view.js";

const API_URL = new URLSearchParams(location.search).get("api");
const SERBIA_CENTER = [44.0165, 21.0059];
const status = document.querySelector("#status");
const resultTitle = document.querySelector("#result-title");
const resultCount = document.querySelector("#result-count");
const form = document.querySelector("#search");
let latestRequest = 0;
const FETCH_TIMEOUT_MS = 15000;
const CONNECTION_HELP = "Nije moguće učitati punjače. Adresa možda nije ispravna. Koristite adresu koju ispisuje start skripta.";

function setStatus(message, state) {
  status.textContent = message;
  status.dataset.state = state;
  document.querySelector("#map").setAttribute("aria-busy", state === "loading");
}

if (!window.L || !L.markerClusterGroup) {
  resultCount.textContent = "Mapa nije dostupna";
  setStatus("Mapa nije učitana. Proverite internet vezu i osvežite stranicu.", "error");
} else {
  // Keep markers stable during zoom and popup placement; avoid transient duplicates and motion.
  const map = L.map("map", {
    scrollWheelZoom: true, zoomAnimation: false, fadeAnimation: false, markerZoomAnimation: false,
  }).setView(SERBIA_CENTER, 7);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    maxZoom: 19,
  }).addTo(map);
  const markers = L.markerClusterGroup({
    animate: false, showCoverageOnHover: false, removeOutsideVisibleBounds: false,
    spiderfyDistanceMultiplier: 1.5,
    iconCreateFunction(cluster) {
      const label = document.createElement("span");
      label.textContent = cluster.getChildCount();
      label.setAttribute("aria-label", `Grupa od ${cluster.getChildCount()} punjača`);
      label.dataset.chargerIds = cluster.getAllChildMarkers().map((m) => m.options.chargerId).join(" ");
      return L.divIcon({ html: label, className: "charger-cluster", iconSize: [44, 44] });
    },
  }).addTo(map);

  const dialog = document.querySelector("#charger-details");
  const detailStatus = document.querySelector("#details-status");
  const detailContent = document.querySelector("#details-content");
  let latestDetail = 0;
  let detailController;

  dialog.addEventListener("close", () => {
    latestDetail++;
    detailController?.abort();
  });

  async function showDetails(id) {
    const request = ++latestDetail;
    detailController?.abort();
    const controller = new AbortController();
    detailController = controller;
    const timeout = setTimeout(() => controller.abort(), FETCH_TIMEOUT_MS);
    detailContent.replaceChildren();
    detailStatus.textContent = "Učitavanje detalja…";
    if (!dialog.open) dialog.showModal();
    try {
      const url = `${API_URL.replace(/\/$/, "")}/chargers/${encodeURIComponent(id)}`;
      const response = await fetch(url, { cache: "no-store", signal: controller.signal });
      const data = await response.json();
      if (request !== latestDetail) return;
      if (!response.ok) {
        detailStatus.textContent = response.status === 404
          ? "Punjač nije pronađen. Osvežite pretragu."
          : "Detalji nisu dostupni. Pokušajte ponovo.";
        return;
      }
      if (!data.charger || typeof data.charger !== "object") throw new Error("Invalid detail response");
      detailContent.replaceChildren(detailsFor(data.charger));
      detailStatus.textContent = "Detalji su učitani.";
    } catch {
      if (request === latestDetail) detailStatus.textContent = "Detalji nisu dostupni. Pokušajte ponovo.";
    } finally {
      clearTimeout(timeout);
    }
  }

  function showChargers(data) {
    markers.clearLayers();
    for (const charger of data.chargers) {
      const symbol = document.createElement("span");
      symbol.className = "pin-symbol";
      symbol.append(lightningIcon());
      const icon = L.divIcon({
        className: "charger-pin", html: symbol,
        iconSize: [32, 38], iconAnchor: [16, 38], popupAnchor: [0, -35],
      });
      const marker = L.marker([charger.latitude, charger.longitude], {
        icon, title: valueLabel(charger.title), keyboard: true, chargerId: charger.chargerId,
      }).bindPopup(popupFor(charger, showDetails), {
        maxWidth: Math.min(310, map.getSize().x - 110), minWidth: 220,
        autoPanPaddingTopLeft: [65, 15], autoPanPaddingBottomRight: [20, 130],
        maxHeight: Math.max(120, Math.min(440, map.getSize().y - 220)),
      });
      // Clustered children receive a DOM element only when they become visible.
      marker.on("add", () => {
        const element = marker.getElement();
        element.dataset.chargerId = charger.chargerId;
        element.addEventListener("keydown", (event) => {
          if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            marker.openPopup();
          }
        });
        element.setAttribute("aria-label", `Detalji punjača: ${valueLabel(charger.title)}`);
      });
      marker.addTo(markers);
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

  async function loadChargers(town, national = false) {
    const request = ++latestRequest;
    setStatus("Učitavanje punjača…", "loading");
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), FETCH_TIMEOUT_MS);
    try {
      if (!API_URL) throw new Error("Missing local API configuration");
      const url = new URL(`${API_URL.replace(/\/$/, "")}/chargers`);
      url.searchParams.set(national ? "all" : "town", national ? "true" : town);
      const response = await fetch(url, { cache: "no-store", signal: controller.signal });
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
            : CONNECTION_HELP,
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
      setStatus(CONNECTION_HELP, "error");
    } finally {
      clearTimeout(timeout);
    }
  }

  document.querySelector("#all-serbia").addEventListener("click", () => loadChargers(null, true));
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    loadChargers(document.querySelector("#town").value);
  });
  loadChargers(document.querySelector("#town").value);
}
