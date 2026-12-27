import { test, expect, siteUrl, apiUrl, fixture, controlled, openRealPage,
  markers, heading, state, openPopup, fulfill } from "./helpers.js";

const addressHelp = /Adresa.*ispravna.*Koristite.*start skripta/s;

test("PDF search is in the top banner before results on both viewports", async ({ page }) => {
  await openRealPage(page);
  const banner = page.getByRole("banner");
  await expect(banner.getByLabel("Grad", { exact: true })).toBeInViewport();
  await expect(banner.getByRole("button", { name: "Pretražite", exact: true })).toBeInViewport();
  expect((await banner.boundingBox()).y).toBe(0);
  const search = await banner.getByLabel("Grad", { exact: true }).boundingBox();
  expect((await heading(page).boundingBox()).y).toBeGreaterThan(search.y + search.height);
  await expect(page.getByRole("complementary")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: /Pronađi punjenje|Nastavi put/ })).toHaveCount(0);
});

test("the map uses full width and footer ends at the viewport without blank space", async ({ page }) => {
  await openRealPage(page);
  const map = await page.getByRole("region", { name: "Mapa punjača u Srbiji" }).boundingBox();
  const viewport = page.viewportSize();
  expect(map.x).toBe(0);
  expect(map.width).toBe(viewport.width);
  const footer = page.getByRole("contentinfo");
  await expect(footer).toBeInViewport({ ratio: 1 });
  const box = await footer.boundingBox();
  expect(box.y + box.height).toBeCloseTo(viewport.height, 0);
});

test("SVG replaces font lightning and removed decorations do not cover the map", async ({ page }) => {
  await controlled(page, [fixture()]);
  await expect(page.getByRole("banner").locator("svg")).toBeVisible();
  await expect(markers(page).locator("svg")).toBeVisible();
  await expect(page.getByText(/SRBIJA · MAPA PUNJAČA/)).toHaveCount(0);
  await expect(page.getByRole("banner").locator(".header-badge")).toHaveCount(0);
  await expect(page.locator("body")).not.toContainText("ϟ");
});

test("verification availability note belongs in the popup only", async ({ page }) => {
  await controlled(page, [fixture()]);
  const note = "Verifikacija ne znači da je punjač trenutno slobodan.";
  await expect(page.getByText(note, { exact: true })).toHaveCount(0);
  const popup = await openPopup(page, "901");
  await expect(popup.getByText(note, { exact: true })).toBeVisible();
});

for (const failure of ["missing", "network"]) {
  test(`unusable API ${failure} explains the full start-script address`, async ({ page }) => {
    if (failure === "network") {
      await page.route(apiUrl + "/chargers?**", (route) => route.abort("connectionrefused"));
    }
    const url = new URL(siteUrl);
    if (failure === "missing") url.searchParams.delete("api");
    await page.goto(url.href);
    await expect(state(page)).toHaveAttribute("data-state", "error");
    await expect(state(page)).toHaveText(addressHelp);
  });
}

test("fetch timeout bounds loading using the browser clock", async ({ page }) => {
  await page.clock.install();
  let release;
  const gate = new Promise((resolve) => { release = resolve; });
  await page.route(apiUrl + "/chargers?**", async (route) => {
    await gate;
    await fulfill(route, { count: 0, chargers: [], townLabel: "Late" });
  });
  try {
    await page.goto(siteUrl);
    await expect(state(page)).toHaveAttribute("data-state", "loading");
    await page.clock.fastForward(16000);
    await expect(state(page)).toHaveAttribute("data-state", "error");
    await expect(state(page)).toHaveText(addressHelp);
  } finally {
    release();
  }
});

test("wheel input actually changes map zoom", async ({ page }) => {
  const zooms = [];
  page.on("request", (request) => {
    const match = request.url().match(/tile\.openstreetmap\.org\/(\d+)\//);
    if (match) zooms.push(Number(match[1]));
  });
  await controlled(page, [fixture()]);
  expect(zooms.length).toBeGreaterThan(0);
  const before = Math.max(...zooms);
  const box = await page.getByRole("region", { name: "Mapa punjača u Srbiji" }).boundingBox();
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.wheel(0, -400);
  await expect.poll(() => Math.max(...zooms)).toBeGreaterThan(before);
});

test("Leaflet has SRI/crossorigin and loads successfully", async ({ page }) => {
  await controlled(page, [fixture()]);
  for (const selector of ["script[src*='leaflet@']", "link[href*='leaflet@']"]) {
    await expect(page.locator(selector)).toHaveAttribute("integrity", /^sha384-[A-Za-z0-9+/]+=*$/);
    await expect(page.locator(selector)).toHaveAttribute("crossorigin", "anonymous");
  }
  expect(await page.evaluate(() => L.version)).toBe("1.9.4");
});

function luminance(value) {
  const rgb = value.match(/[\d.]+/g).slice(0, 3).map(Number).map((n) => n / 255)
    .map((c) => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2];
}

async function metrics(locator) {
  return locator.evaluateAll((nodes) => nodes.map((node) => {
    let parent = node;
    while (parent.parentElement && ["rgba(0, 0, 0, 0)", "transparent"].includes(getComputedStyle(parent).backgroundColor)) {
      parent = parent.parentElement;
    }
    const style = getComputedStyle(node);
    return { text: node.textContent, size: parseFloat(style.fontSize),
      color: style.color, background: getComputedStyle(parent).backgroundColor };
  }));
}

test("application text and popup meet font-size and contrast requirements", async ({ page }) => {
  await controlled(page, [fixture()]);
  const popup = await openPopup(page, "901");
  const primary = [
    ...await metrics(page.getByLabel("Grad", { exact: true })),
    ...await metrics(page.getByRole("button", { name: /Pretraži/ })),
    ...await metrics(state(page)), ...await metrics(heading(page)),
    ...await metrics(popup.locator("h3,dt,dd,p")),
  ];
  const secondary = await metrics(page.getByRole("contentinfo").locator("p,a"));
  for (const value of primary) expect(value.size, value.text).toBeGreaterThanOrEqual(14);
  for (const value of secondary) expect(value.size, value.text).toBeGreaterThanOrEqual(12);
  for (const value of [...primary, ...secondary]) {
    const a = luminance(value.color), b = luminance(value.background);
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    expect(ratio, value.text).toBeGreaterThanOrEqual(4.5);
  }
});
