import { test, expect, siteUrl, apiUrl, fixture, fulfill, controlled,
  state, heading, openPopup, expectField } from "./helpers.js";

test("controlled missing data, zero, Ne and hostile HTML stay safe", async ({ page }) => {
  const title = '<img src=x onerror="window.injected=true">';
  await controlled(page, [fixture({ title, townRaw: null, postcode: null,
    addressLine1: null, numberOfConnectors: 0, townSource: "coordinates",
    dataProviderUrl: "javascript:alert(1)" })]);
  const article = await openPopup(page, "901");
  await expect(article.getByRole("heading")).toHaveText(title);
  await expect(article.locator("img,script")).toHaveCount(0);
  await expectField(article, "Adresa", "N/A");
  await expectField(article, "Grad iz izvora", "N/A");
  await expectField(article, "Poštanski broj", "N/A");
  await expectField(article, "Broj priključaka", "0");
  await expectField(article, "Broj mesta", "4");
  await expectField(article, "Verifikovan", "Ne");
  await expectField(article, "Grad za pretragu", "Beograd (određen po koordinatama)");
  await expect(article.getByRole("link")).toHaveCount(0);
  expect(await page.evaluate(() => window.injected)).toBeUndefined();
});

test("controlled partial connectors and missing verification remain N/A", async ({ page }) => {
  await controlled(page, [fixture({ numberOfConnectors: null, isRecentlyVerified: null })]);
  const article = await openPopup(page, "901");
  await expectField(article, "Broj priključaka", "N/A");
  await expectField(article, "Verifikovan", "N/A");
  await expectField(article, "Broj mesta", "4");
});

test("controlled HTTP500 shows a clear error without server internals", async ({ page }) => {
  await page.route(apiUrl + "/chargers?**", (route) => fulfill(route, { message: "private-server-detail" }, 500));
  await page.goto(siteUrl);
  await expect(state(page)).toContainText("Nije moguće učitati");
  await expect(state(page)).not.toContainText("private-server-detail");
});

test("controlled slow older response cannot overwrite a newer result", async ({ page }) => {
  let release;
  const gate = new Promise((resolve) => { release = resolve; });
  let arrived;
  const oldArrived = new Promise((resolve) => { arrived = resolve; });
  await page.route(apiUrl + "/chargers?**", async (route) => {
    const town = new URL(route.request().url()).searchParams.get("town");
    if (town === "Stari grad") { arrived(); await gate; }
    await fulfill(route, { town: "test", townLabel: town, count: 1, chargers: [fixture()] });
  });
  await page.goto(siteUrl);
  await expect(state(page)).toHaveAttribute("data-state", "success");
  await page.getByLabel("Grad", { exact: true }).fill("Stari grad");
  await page.getByRole("button", { name: /Pretraži/ }).click();
  await oldArrived;
  await expect(state(page)).toHaveText("Učitavanje punjača…");
  await page.getByLabel("Grad", { exact: true }).fill("Novi grad");
  await page.getByRole("button", { name: /Pretraži/ }).click();
  await expect(heading(page)).toHaveText("Rezultati za: Novi grad");
  const oldResponse = page.waitForResponse((r) => new URL(r.url()).searchParams.get("town") === "Stari grad");
  release();
  await (await oldResponse).finished();
  // Observe the next browser render after the released response has finished.
  await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(resolve)));
  await expect(heading(page)).toHaveText("Rezultati za: Novi grad");
});
