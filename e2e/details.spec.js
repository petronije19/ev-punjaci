import { test, expect, openRealPage, openPopup, apiUrl, fixture, controlled,
  fulfill, expectField } from "./helpers.js";

const value = (v) => v === null || v === undefined || v === "" ? "N/A" : String(v);

test("real detail endpoint shows stored connectors price and source", async ({ page }) => {
  const data = await openRealPage(page);
  const id = data.chargers[0].chargerId;
  await openPopup(page, id);
  const response = page.waitForResponse(apiUrl + "/chargers/" + id);
  await page.getByRole("button", { name: "Više detalja", exact: true }).click();
  const result = await response;
  expect(result.status()).toBe(200);
  const { charger } = await result.json();
  const dialog = page.getByRole("dialog", { name: "Detalji punjača", exact: true });
  await expect(dialog).toBeVisible();
  await expectField(dialog, "ID", id);
  await expectField(dialog, "Cena", value(charger.usageCost));
  await expect(dialog.getByText(value(charger.dataProviderName), { exact: true })).toBeVisible();
  for (const [index, connection] of (charger.connections || []).entries()) {
    const group = dialog.getByRole("group", { name: `Priključak ${index + 1}`, exact: true });
    await expectField(group, "Tip konektora", value(connection.type));
    await expectField(group, "Snaga", connection.powerKw === null || connection.powerKw === undefined ? "N/A" : `${connection.powerKw} kW`);
    await expectField(group, "Količina", value(connection.quantity));
  }
  await page.keyboard.press("Escape");
  await expect(dialog).not.toBeVisible();
});

test("details preserve missing zero and untrusted text without unsafe links", async ({ page }) => {
  await controlled(page, [fixture()]);
  const charger = fixture({ title: '<img src=x onerror="window.attacked=true">', usageCost: null,
    dataProviderName: "Nepouzdan izvor", dataProviderUrl: "javascript:alert(1)",
    connections: [{ type: "<b>Type 2</b>", powerKw: 0, quantity: 0 }, {}] });
  await page.route(apiUrl + "/chargers/901", (route) => fulfill(route, { charger }));
  await openPopup(page, "901");
  await page.getByRole("button", { name: "Više detalja", exact: true }).click();
  const dialog = page.getByRole("dialog", { name: "Detalji punjača", exact: true });
  await expect(dialog.getByRole("heading", { name: charger.title, exact: true })).toBeVisible();
  await expectField(dialog, "Cena", "N/A");
  const first = dialog.getByRole("group", { name: "Priključak 1", exact: true });
  await expectField(first, "Tip konektora", "<b>Type 2</b>");
  await expectField(first, "Snaga", "0 kW");
  await expectField(first, "Količina", "0");
  const second = dialog.getByRole("group", { name: "Priključak 2", exact: true });
  for (const field of ["Tip konektora", "Snaga", "Količina"]) await expectField(second, field, "N/A");
  await expect(dialog.locator("img, b, a[href^='javascript:']")).toHaveCount(0);
  expect(await page.evaluate(() => window.attacked)).toBeUndefined();
  await dialog.getByRole("button", { name: "Zatvorite detalje", exact: true }).click();
  await expect(dialog).not.toBeVisible();
});

for (const status of [404, 500]) {
  test(`details explain HTTP ${status} without exposing server text`, async ({ page }) => {
    await controlled(page, [fixture()]);
    await page.route(apiUrl + "/chargers/901", (route) => fulfill(route, { message: "private detail" }, status));
    await openPopup(page, "901");
    await page.getByRole("button", { name: "Više detalja", exact: true }).click();
    const dialog = page.getByRole("dialog", { name: "Detalji punjača", exact: true });
    await expect(dialog.getByRole("status")).toContainText(status === 404 ? "nije pronađen" : "Pokušajte ponovo");
    await expect(dialog).not.toContainText("private detail");
  });
}
