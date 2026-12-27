import { test, openRealPage, markers, openPopup } from "./helpers.js";

test("save page and popup review images", async ({ page }, info) => {
  const data = await openRealPage(page);
  const full = info.outputPath("page.png");
  await page.screenshot({ path: full, fullPage: true });
  const id = data.chargers[0].chargerId;
  await openPopup(page, id);
  const popup = info.outputPath("popup.png");
  await page.screenshot({ path: popup, fullPage: true });
  console.log("review images", info.project.name, full, popup);
});
