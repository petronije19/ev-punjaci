import { test, expect, openRealPage, markers, openPopup } from "./helpers.js";

test("popup title is not covered by map zoom controls", async ({ page }) => {
  await openRealPage(page);
  const id = await markers(page).evaluateAll((nodes) => nodes.map((node) => ({
    id: node.dataset.chargerId, z: Number(getComputedStyle(node).zIndex),
  })).sort((a, b) => b.z - a.z)[0].id);
  const article = await openPopup(page, id);
  const title = article.getByRole("heading");
  await expect(title).toBeVisible();
  expect(await title.evaluate((node) => {
    const box = node.getBoundingClientRect();
    const at = document.elementFromPoint(box.x + 2, box.y + box.height / 2);
    return node === at || node.contains(at);
  })).toBe(true);
});
