import { test as base, expect } from "@playwright/test";

export const siteUrl = process.env.E2E_SITE_URL;
export const apiUrl = new URL(siteUrl).searchParams.get("api");
export const siteOrigin = new URL(siteUrl).origin;
const tile = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aY4sAAAAASUVORK5CYII=", "base64");

export const test = base.extend({
  page: async ({ page }, use) => {
    const ocm = [];
    page.on("request", (request) => {
      if (new URL(request.url()).hostname === "api.openchargemap.io") ocm.push(request.url());
    });
    await page.route(/^https:\/\/(?:[a-c]\.)?tile\.openstreetmap\.org\//, (route) =>
      route.fulfill({ contentType: "image/png", body: tile }));
    await page.route("https://api.openchargemap.io/**", (route) => route.abort());
    await use(page);
    expect(ocm, "The browser must never call the OCM API").toEqual([]);
  },
});
export { expect };

export const markers = (page) => page.getByRole("button", { name: /^Detalji punjača:/ });
export const heading = (page) => page.getByRole("heading", { name: /^Rezultati za:/ });
export const state = (page) => page.getByRole("status");
export const countPattern = (count) => new RegExp(`^Prikazan(?:o|a)? ${count} punjač(?:a)?$`);

export async function openRealPage(page) {
  const response = page.waitForResponse((r) =>
    r.url().startsWith(apiUrl + "/chargers?") && new URL(r.url()).searchParams.get("town") === "Beograd");
  await page.goto(siteUrl);
  const result = await response;
  expect(result.status()).toBe(200);
  expect(result.headers()["access-control-allow-origin"]).toBe(siteOrigin);
  const data = await result.json();
  await expect(state(page)).toHaveAttribute("data-state", data.count ? "success" : "empty");
  await expect(page.getByText(countPattern(data.count), { exact: true })).toBeVisible();
  return data;
}

export async function search(page, town, keyboard = false) {
  const response = page.waitForResponse((r) =>
    r.url().startsWith(apiUrl + "/chargers?") && new URL(r.url()).searchParams.get("town") === town);
  await page.getByLabel("Grad", { exact: true }).fill(town);
  if (keyboard) await page.getByLabel("Grad", { exact: true }).press("Enter");
  else await page.getByRole("button", { name: /Pretraži/ }).click();
  return response;
}

export function fixture(overrides = {}) {
  return {
    chargerId: "901", title: "Test lokacija", latitude: 44.81, longitude: 20.46,
    town: "beograd", townLabel: "Beograd", townRaw: "Novi Beograd", townSource: "text",
    postcode: "11070", addressLine1: "Test ulica", numberOfConnectors: 2,
    numberOfPoints: 4, isRecentlyVerified: false, dataProviderName: "Izvor",
    dataProviderUrl: "https://example.org/", ...overrides,
  };
}

export function fulfill(route, body, status = 200) {
  return route.fulfill({ status, contentType: "application/json",
    headers: { "Access-Control-Allow-Origin": siteOrigin }, body: JSON.stringify(body) });
}

export async function controlled(page, chargers, label = "Beograd") {
  await page.route(apiUrl + "/chargers?**", (route) =>
    fulfill(route, { town: "beograd", townLabel: label, count: chargers.length, chargers }));
  await page.goto(siteUrl);
  await expect(state(page)).toHaveAttribute("data-state", chargers.length ? "success" : "empty");
}

export async function mapIds(page) {
  return page.locator(".leaflet-marker-icon").evaluateAll((nodes) => nodes.flatMap((node) => {
    if (node.dataset.chargerId) return [node.dataset.chargerId];
    const members = node.querySelector("[data-charger-ids]");
    return members ? members.dataset.chargerIds.split(" ") : [];
  }).sort());
}

export async function openPopup(page, id) {
  const candidate = markers(page).and(page.locator(`[data-charger-id="${id}"]`));
  // Expand the visible group containing this charger through the same UI as a user.
  for (let level = 0; level < 20 && await candidate.count() === 0; level++) {
    const group = page.getByRole("button", { name: /^Grupa od/ }).filter({
      has: page.locator(`[data-charger-ids~="${id}"]`),
    });
    await group.click();
  }
  await candidate.scrollIntoViewIfNeeded();
  await candidate.click();
  const article = page.getByRole("article");
  await expect(article).toHaveCount(1);
  await expect(article).toBeVisible();
  const container = page.locator(".leaflet-popup").filter({ has: article });
  await expect(container).toHaveCSS("opacity", "1");
  await expect.poll(async () => {
    const popup = await container.boundingBox();
    const map = await page.getByRole("region", { name: "Mapa punjača u Srbiji" }).boundingBox();
    return Boolean(popup && map && popup.x >= map.x && popup.y >= map.y &&
      popup.x + popup.width <= map.x + map.width && popup.y + popup.height <= map.y + map.height);
  }).toBe(true);
  return article;
}

export async function expectField(article, name, value) {
  // Description-list terms have no implicit accessible name; keep scope in the article.
  await expect(article.getByText(name, { exact: true }).locator("+ dd")).toHaveText(value);
}
