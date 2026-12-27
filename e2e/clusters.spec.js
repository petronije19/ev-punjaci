import { test, expect, controlled, fixture, openPopup, expectField, markers,
  countPattern } from "./helpers.js";

test("coincident chargers remain individually reachable inside a counted group", async ({ page }) => {
  const chargers = ["901", "902", "903"].map((chargerId) => fixture({ chargerId }));
  await controlled(page, chargers);
  const group = page.getByRole("button", { name: "Grupa od 3 punjača", exact: true });
  await expect(group).toBeVisible();
  await expect(page.getByText(countPattern(3))).toBeVisible();
  await group.focus();
  await page.keyboard.press("Enter");
  await expect(markers(page)).toHaveCount(3);
  for (const charger of chargers) {
    const popup = await openPopup(page, charger.chargerId);
    await expectField(popup, "ID", charger.chargerId);
    await page.getByRole("button", { name: "Close popup" }).click();
  }
  await expect(page.getByText(countPattern(3))).toBeVisible();
});

test("markercluster uses pinned SRI resources and actually loads", async ({ page }) => {
  await controlled(page, [fixture()]);
  const resources = page.locator("script[src*='leaflet.markercluster@'],link[href*='leaflet.markercluster@']");
  await expect(resources).toHaveCount(2);
  for (const resource of await resources.all()) {
    await expect(resource).toHaveAttribute("integrity", /^sha384-[A-Za-z0-9+/]+=*$/);
    await expect(resource).toHaveAttribute("crossorigin", "anonymous");
  }
  expect(await page.evaluate(() => typeof L.markerClusterGroup)).toBe("function");
});
