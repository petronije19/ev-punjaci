import { test, expect, openRealPage, apiUrl, heading, countPattern, markers,
  controlled, fixture, fulfill } from "./helpers.js";

test("national view matches the real API and can return to town search", async ({ page }) => {
  await openRealPage(page);
  const response = page.waitForResponse((r) => r.url() === apiUrl + "/chargers?all=true");
  await page.getByRole("button", { name: "Cela Srbija", exact: true }).click();
  const result = await response;
  expect(result.status()).toBe(200);
  const data = await result.json();
  await expect(heading(page)).toHaveText("Rezultati za: Cela Srbija");
  await expect(page.getByText(countPattern(data.count))).toBeVisible();
  expect((await markers(page).evaluateAll((nodes) => nodes.map((n) => n.dataset.chargerId))).sort())
    .toEqual(data.chargers.map((c) => c.chargerId).sort());
  await page.getByLabel("Grad", { exact: true }).fill("Zemun");
  await page.getByLabel("Grad", { exact: true }).press("Enter");
  await expect(heading(page)).toHaveText("Rezultati za: Beograd");
});

test("national view includes a charger without known town", async ({ page }) => {
  await controlled(page, [fixture()]);
  await page.route(apiUrl + "/chargers?all=true", (route) => fulfill(route, {
    town: null, townLabel: "Cela Srbija", count: 1,
    chargers: [fixture({ town: undefined, townRaw: null, townLabel: null, townSource: "unknown" })],
  }));
  await page.getByRole("button", { name: "Cela Srbija", exact: true }).click();
  await expect(heading(page)).toHaveText("Rezultati za: Cela Srbija");
  await expect(markers(page)).toHaveCount(1);
  await expect(page.getByText(countPattern(1))).toBeVisible();
});
