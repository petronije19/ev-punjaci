import { test, expect, apiUrl, siteOrigin, openRealPage, search, heading,
  countPattern } from "./helpers.js";

for (const [input, canonical] of [
  ["beograd", "Beograd"], [" BEOGRAD ", "Beograd"],
  ["Београд", "Beograd"], ["Zemun", "Beograd"], ["  Novi   Sad ", "Novi Sad"],
]) {
  test(`PDF normalization ${JSON.stringify(input)} equals canonical ${canonical}`, async ({ page, request }) => {
    // Independent canonical API read: a broken alias must not pass merely because
    // its own (possibly empty) response matches the page.
    const reference = await request.get("http://127.0.0.1:4566/chargers", {
      params: { town: canonical }, headers: { Host: new URL(apiUrl).host, Origin: siteOrigin },
    });
    expect(reference.status()).toBe(200);
    const expected = await reference.json();
    await openRealPage(page);
    const response = await search(page, input, true);
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(data.chargers.map((c) => c.chargerId).sort()).toEqual(expected.chargers.map((c) => c.chargerId).sort());
    await expect(heading(page)).toHaveText("Rezultati za: " + expected.townLabel);
    await expect(page.getByText(countPattern(expected.count), { exact: true })).toBeVisible();
  });
}
