// Pure labels are shared by the page and Node's built-in tests.
export function countMessage(count) {
  const last = count % 10;
  const lastTwo = count % 100;
  if (last === 1 && lastTwo !== 11) return `Prikazan ${count} punjač`;
  if (last >= 2 && last <= 4 && (lastTwo < 12 || lastTwo > 14)) {
    return `Prikazana ${count} punjača`;
  }
  return `Prikazano ${count} punjača`;
}

export function valueLabel(value) {
  if (value === null || value === undefined || String(value).trim() === "") {
    return "N/A";
  }
  return String(value);
}

export function verificationLabel(value) {
  return value === true ? "Da" : value === false ? "Ne" : "N/A";
}

export function safeProviderUrl(value) {
  if (typeof value !== "string" || !/^https?:\/\//i.test(value.trim())) return null;
  try {
    return new URL(value.trim()).href;
  } catch {
    return null;
  }
}

export function popupFor(charger, onDetails) {
  const popup = document.createElement("article");
  popup.className = "charger-popup";
  const title = document.createElement("h3");
  title.textContent = valueLabel(charger.title);
  popup.append(title);
  if (onDetails) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Više detalja";
    button.addEventListener("click", () => onDetails(charger.chargerId));
    popup.append(button);
  }
  const details = document.createElement("dl");
  const fields = [
    ["Adresa", valueLabel(charger.addressLine1)],
    ["Grad iz izvora", valueLabel(charger.townRaw)],
    ["Poštanski broj", valueLabel(charger.postcode)],
    ["Broj priključaka", valueLabel(charger.numberOfConnectors)],
    ["Broj mesta", valueLabel(charger.numberOfPoints)],
    ["Verifikovan", verificationLabel(charger.isRecentlyVerified)],
    ["ID", valueLabel(charger.chargerId)],
  ];
  if (charger.townSource === "coordinates") {
    fields.splice(2, 0, [
      "Grad za pretragu",
      `${valueLabel(charger.townLabel)} (određen po koordinatama)`,
    ]);
  }
  for (const [label, value] of fields) {
    const term = document.createElement("dt");
    const description = document.createElement("dd");
    term.textContent = label;
    description.textContent = value;
    details.append(term, description);
  }
  popup.append(details);
  const source = document.createElement("p");
  source.className = "popup-source";
  const url = safeProviderUrl(charger.dataProviderUrl);
  const provider = document.createElement(url ? "a" : "span");
  provider.textContent = valueLabel(charger.dataProviderName);
  if (url) {
    provider.href = url;
    provider.target = "_blank";
    provider.rel = "noopener noreferrer";
  }
  source.append(document.createTextNode("Izvor: "), provider);
  popup.append(source);
  const note = document.createElement("p");
  note.className = "verification-note";
  note.textContent = "Verifikacija ne znači da je punjač trenutno slobodan.";
  popup.append(note);
  popup.tabIndex = 0;
  return popup;
}

export function lightningIcon() {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
  path.setAttribute("d", "M13 2 4 14h7l-1 8 10-12h-7z");
  path.setAttribute("fill", "currentColor");
  svg.append(path);
  return svg;
}

export function connectionFields(connection) {
  return [
    ["Tip konektora", valueLabel(connection.type)],
    ["Snaga", connection.powerKw === null || connection.powerKw === undefined
      ? "N/A" : `${valueLabel(connection.powerKw)} kW`],
    ["Količina", valueLabel(connection.quantity)],
  ];
}

function appendFields(parent, fields) {
  const list = document.createElement("dl");
  for (const [label, value] of fields) {
    const term = document.createElement("dt");
    const description = document.createElement("dd");
    term.textContent = label;
    description.textContent = value;
    list.append(term, description);
  }
  parent.append(list);
}

export function detailsFor(charger) {
  const content = popupFor(charger);
  appendFields(content, [
    ["Cena", valueLabel(charger.usageCost)],
    ["Licenca izvora", valueLabel(charger.dataProviderLicense)],
  ]);
  const connections = Array.isArray(charger.connections) ? charger.connections : [];
  const heading = document.createElement("h3");
  heading.textContent = "Priključci";
  content.append(heading);
  if (!connections.length) {
    const missing = document.createElement("p");
    missing.textContent = "N/A";
    content.append(missing);
  }
  connections.forEach((connection, index) => {
    const section = document.createElement("section");
    const name = `Priključak ${index + 1}`;
    section.setAttribute("role", "group");
    section.setAttribute("aria-label", name);
    const title = document.createElement("h4");
    title.textContent = name;
    section.append(title);
    appendFields(section, connectionFields(connection));
    content.append(section);
  });
  return content;
}
