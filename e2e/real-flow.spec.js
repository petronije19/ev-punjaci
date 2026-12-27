import { test, expect, siteUrl, apiUrl, openRealPage, search, heading,
  markers, state, countPattern, openPopup, expectField } from "./helpers.js";

test("default Beograd comes from the real API and map IDs match", async ({ page }) => {
  const data = await openRealPage(page);
  await expect(page.getByLabel("Grad", { exact: true })).toHaveValue("Beograd");
  await expect(heading(page)).toHaveText("Rezultati za: " + data.townLabel);
  await expect(markers(page)).toHaveCount(data.chargers.length);
  const ids = await markers(page).evaluateAll((nodes) => nodes.map((n) => n.dataset.chargerId).sort());
  expect(ids).toEqual(data.chargers.map((c) => c.chargerId).sort());
});

for (const [town, keyboard] of [
  ["beograd", false], [" BEOGRAD ", true], ["Београд", true],
  ["Zemun", false], ["  Novi   Sad ", true],
]) {
  test(`real search ${JSON.stringify(town)} with ${keyboard ? "Enter" : "button"}`, async ({ page }) => {
    await openRealPage(page);
    const response = await search(page, town, keyboard);
    expect(response.status()).toBe(200);
    const data = await response.json();
    await expect(heading(page)).toHaveText("Rezultati za: " + data.townLabel);
    await expect(page.getByText(countPattern(data.count), { exact: true })).toBeVisible();
    await expect(markers(page)).toHaveCount(data.chargers.length);
    const ids = await markers(page).evaluateAll((nodes) => nodes.map((n) => n.dataset.chargerId).sort());
    expect(ids).toEqual(data.chargers.map((c) => c.chargerId).sort());
  });
}

test("a real marker click shows every required popup field", async ({ page }) => {
  const data = await openRealPage(page);
  expect(data.chargers.length).toBeGreaterThan(0);
  // The topmost marker avoids clicking through overlapping real locations.
  const id = await markers(page).evaluateAll((nodes) => nodes.map((node, index) => ({
    id: node.dataset.chargerId, z: Number(getComputedStyle(node).zIndex), index,
  })).sort((a, b) => b.z - a.z || b.index - a.index)[0].id);
  const charger = data.chargers.find((c) => c.chargerId === id);
  const article = await openPopup(page, id);
  await expect(article.getByRole("heading")).toHaveText(charger.title || "N/A");
  for (const [field, value] of [
    ["Adresa", charger.addressLine1], ["Grad iz izvora", charger.townRaw],
    ["Poštanski broj", charger.postcode], ["Broj priključaka", charger.numberOfConnectors],
    ["Broj mesta", charger.numberOfPoints], ["ID", charger.chargerId],
  ]) await expectField(article, field, value === null || value === undefined || value === "" ? "N/A" : String(value));
  await expectField(article, "Verifikovan", charger.isRecentlyVerified === true ? "Da" : charger.isRecentlyVerified === false ? "Ne" : "N/A");
});

test("Palilula explains the ambiguity instead of a silent zero", async ({ page }) => {
  await openRealPage(page);
  const response = await search(page, "Palilula");
  expect(response.status()).toBe(400);
  await expect(state(page)).toContainText("Beogradu i Nišu");
  await expect(markers(page)).toHaveCount(0);
});

test("unknown city shows an explicit empty result", async ({ page }) => {
  await openRealPage(page);
  const response = await search(page, "Grad koji ne postoji");
  expect(response.status()).toBe(200);
  const data = await response.json();
  expect(data.chargers).toEqual([]);
  await expect(state(page)).toContainText("Nema rezultata");
  await expect(page.getByText(countPattern(data.count), { exact: true })).toBeVisible();
});

test("footer attribution is visible and controls fit the viewport", async ({ page }) => {
  await openRealPage(page);
  for (const name of ["Open Charge Map", "OpenStreetMap", "GeoNames"]) {
    const link = page.getByRole("contentinfo").getByRole("link", { name, exact: true });
    await expect(link).toBeVisible();
    await expect(link).toHaveAttribute("href", /^https:\/\//);
  }
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test("the real API denies browser reads from a different origin", async ({ page }) => {
  await page.goto("http://localhost:8099/?api=" + encodeURIComponent(apiUrl));
  await page.getByRole("button", { name: "Proveri CORS" }).click();
  await expect(page.getByRole("status", { name: "CORS provera" })).toHaveText("Blokirano");
});
