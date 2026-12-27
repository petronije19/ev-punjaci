// Visual evidence is captured after the map's zoom transition and tile loading.
import { mkdir, writeFile } from "node:fs/promises";
import { openPage } from "./cdp.mjs";

const [url, directory] = process.argv.slice(2);
await mkdir(directory, { recursive: true });
const page = await openPage();
try {
  for (const [name, width, height, mobile] of [
    ["desktop", 1440, 1000, false], ["mobile", 390, 844, true],
  ]) {
    await page.send("Emulation.setDeviceMetricsOverride", {
      width, height, mobile, deviceScaleFactor: 1,
    });
    await page.send("Page.navigate", { url });
    await page.waitFor("document.querySelector('#status')?.dataset.state==='success'");
    await page.waitFor("document.querySelectorAll('.leaflet-tile-loaded').length>=4");
    await page.waitFor("!document.querySelector('#map').classList.contains('leaflet-zoom-anim')");
    await new Promise((resolve) => setTimeout(resolve, 800));
    const { cssContentSize: size } = await page.send("Page.getLayoutMetrics");
    const result = await page.send("Page.captureScreenshot", {
      format: "png", captureBeyondViewport: true,
      clip: { x: 0, y: 0, width: size.width, height: size.height, scale: 1 },
    });
    await writeFile(`${directory}/${name}.png`, Buffer.from(result.data, "base64"));
    console.log(name, width, height, "stable map screenshot saved");
  }
} finally {
  page.close();
}
