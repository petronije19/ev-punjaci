import assert from "node:assert/strict";
import { writeFile } from "node:fs/promises";
import { openPage } from "./cdp.mjs";

const page = await openPage();
try {
  await page.send("Emulation.setDeviceMetricsOverride", {
    width: 1440, height: 1000, mobile: false, deviceScaleFactor: 1,
  });
  await page.send("Page.navigate", { url: process.argv[2] });
  await page.waitFor("document.querySelector('#status')?.dataset.state==='success'");
  await page.evaluate("document.querySelector('#town').focus();document.querySelector('#town').select()");
  await page.send("Input.insertText", { text: "Inđija" });
  await page.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 });
  await page.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 });
  await page.waitFor("document.querySelector('#result-title').textContent==='Rezultati za: Inđija'");
  assert.equal(await page.evaluate("document.querySelector('#result-count').textContent"), "Prikazan 1 punjač");
  assert.equal(await page.evaluate("document.querySelectorAll('.leaflet-marker-icon').length"), 1);
  await page.evaluate("document.querySelector('.leaflet-marker-icon').focus()");
  await page.send("Input.dispatchKeyEvent", { type: "keyDown", key: " ", code: "Space", windowsVirtualKeyCode: 32 });
  await page.send("Input.dispatchKeyEvent", { type: "keyUp", key: " ", code: "Space", windowsVirtualKeyCode: 32 });
  await page.waitFor("Boolean(document.querySelector('.charger-popup'))");
  const popup = await page.evaluate(`Object.fromEntries([...document.querySelectorAll('.charger-popup dt')].map(dt=>[dt.textContent,dt.nextElementSibling.textContent]))`);
  assert.equal(popup["Grad iz izvora"], "N/A");
  assert.match(popup["Grad za pretragu"], /Inđija.*određen po koordinatama/);
  assert.equal(popup["Broj priključaka"], "2");
  assert.equal(popup["Broj mesta"], "2");
  assert.equal(popup.Verifikovan, "Ne");
  console.log("Real Inđija search: one marker, singular count, Space opens popup");
  console.log(JSON.stringify(popup));
  await new Promise((resolve) => setTimeout(resolve, 800));
  const image = await page.send("Page.captureScreenshot", { format: "png" });
  await writeFile(process.argv[3], Buffer.from(image.data, "base64"));
} finally {
  page.close();
}
