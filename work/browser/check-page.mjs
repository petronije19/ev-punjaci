import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { openPage } from "./cdp.mjs";

const url = process.argv[2];
assert.ok(url?.startsWith("http://ev-chargers-web-local.s3-website.localhost:4566/"));
const screenshots = process.argv[3] ?? "/tmp/ev-browser-shots";
await mkdir(screenshots, { recursive: true });
const page = await openPage();
const { send, evaluate, waitFor } = page;
const log = (message) => console.log("PASS", message);
const content = (selector) => evaluate(`document.querySelector(${JSON.stringify(selector)})?.textContent`);

async function click(selector) {
  const box = await evaluate(`(() => {
    const element = document.querySelector(${JSON.stringify(selector)});
    element.scrollIntoView({block: 'center'});
    const r = element.getBoundingClientRect();
    return {x:r.x+r.width/2, y:r.y+r.height/2};
  })()`);
  await send("Input.dispatchMouseEvent", { type: "mousePressed", ...box, button: "left", clickCount: 1 });
  await send("Input.dispatchMouseEvent", { type: "mouseReleased", ...box, button: "left", clickCount: 1 });
}

async function search(town, keyboard = false) {
  await evaluate(`(() => {
    const input=document.querySelector('#town');
    input.focus(); input.select();
  })()`);
  await send("Input.insertText", { text: town });
  if (keyboard) {
    await send("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 });
    await send("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 });
  } else {
    await click("#search button");
  }
}

async function ready() {
  await waitFor("document.querySelector('#status')?.dataset.state === 'success'");
}

async function snapshot(name) {
  await evaluate("window.scrollTo(0,0)");
  await waitFor("document.querySelectorAll('.leaflet-tile-loaded').length >= 4");
  const metrics = await send("Page.getLayoutMetrics");
  const size = metrics.cssContentSize;
  const shot = await send("Page.captureScreenshot", {
    format: "png", captureBeyondViewport: true,
    clip: { x: 0, y: 0, width: size.width, height: size.height, scale: 1 },
  });
  await writeFile(`${screenshots}/${name}.png`, Buffer.from(shot.data, "base64"));
  log(`screenshot ${screenshots}/${name}.png`);
}

try {
  await send("Network.enable");
  await send("Network.setBlockedURLs", { urls: ["*api.openchargemap.io*"] });
  await send("Emulation.setDeviceMetricsOverride", { width: 1440, height: 1000, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url });
  await ready();
  const baseline = await evaluate(`(async () => {
    const api=new URLSearchParams(location.search).get('api');
    const data=await fetch(api+'/chargers?town=Beograd').then(r=>r.json());
    const markerIds=[...document.querySelectorAll('.leaflet-marker-icon')].map(e=>e.dataset.chargerId).sort();
    return {expected:data.chargers.map(c=>c.chargerId).sort(), markerIds, count:data.count,
      title:document.querySelector('#result-title').textContent,
      label:document.querySelector('label[for="town"]')?.textContent};
  })()`);
  assert.deepEqual(baseline.markerIds, baseline.expected);
  assert.equal(baseline.title, "Rezultati za: Beograd");
  assert.equal(baseline.label, "Grad");
  assert.ok(baseline.count > 0);
  log(`real default Beograd, ${baseline.count} markers match API IDs, OCM browser requests blocked`);

  for (const town of ["Zemun", "Београд", " BEOGRAD "]) {
    await search(town, true);
    await ready();
    assert.equal(await content("#result-title"), "Rezultati za: Beograd");
    assert.deepEqual(await evaluate("[...document.querySelectorAll('.leaflet-marker-icon')].map(e=>e.dataset.chargerId).sort()"), baseline.expected);
  }
  log("real keyboard Enter: Zemun, Cyrillic and uppercase return identical Beograd markers");
  await search("  Novi   Sad ");
  await ready();
  assert.equal(await content("#result-title"), "Rezultati za: Novi Sad");
  log("extra spaces and real search button: Novi Sad");
  await search("Palilula");
  await waitFor("document.querySelector('#status').dataset.state === 'error'");
  assert.match(await content("#status"), /Beogradu.*Nišu.*Upišite/);
  assert.equal(await evaluate("document.querySelectorAll('.leaflet-marker-icon').length"), 0);
  log("real Palilula explains both cities and clears markers");
  await search("Nepostojeći grad");
  await waitFor("document.querySelector('#status').dataset.state === 'empty'");
  assert.equal(await content("#result-count"), "Prikazano 0 punjača");
  assert.match(await content("#status"), /Nema rezultata/);
  log("real empty search: clear zero count and message");

  const popup = await evaluate(`(async () => {
    const {popupFor}=await import('./charger-view.js');
    const title='<img src=x onerror=window.__injected=true>';
    const popup=popupFor({title, chargerId:'fixture', townRaw:null, postcode:null,
      numberOfConnectors:0, numberOfPoints:4, isRecentlyVerified:false,
      townSource:'coordinates', townLabel:'Čajetina', dataProviderName:'<b>source</b>',
      dataProviderUrl:'javascript:alert(1)'});
    const values=Object.fromEntries([...popup.querySelectorAll('dt')].map(dt=>[dt.textContent,dt.nextElementSibling.textContent]));
    const safe=popupFor({dataProviderName:'Source',dataProviderUrl:'https://example.org/'});
    return {title:popup.querySelector('h3').textContent, images:popup.querySelectorAll('img').length,
      links:popup.querySelectorAll('a').length, values, safeLink:safe.querySelector('a')?.href,
      target:safe.querySelector('a')?.target, rel:safe.querySelector('a')?.rel};
  })()`);
  assert.equal(popup.images, 0);
  assert.match(popup.title, /^<img/);
  assert.equal(popup.links, 0);
  assert.equal(popup.values["Broj priključaka"], "0");
  assert.equal(popup.values["Broj mesta"], "4");
  assert.equal(popup.values.Verifikovan, "Ne");
  assert.equal(popup.values["Grad iz izvora"], "N/A");
  assert.equal(popup.values["Poštanski broj"], "N/A");
  assert.match(popup.values["Grad za pretragu"], /Čajetina.*određen po koordinatama/);
  assert.equal(popup.safeLink, "https://example.org/");
  assert.equal(popup.target, "_blank");
  assert.match(popup.rel, /noopener/);
  log("real DOM: source HTML stays text, no unsafe links, zero/Ne/N/A and coordinate provenance preserved");

  await evaluate(`window.fetch=async()=>new Response(JSON.stringify({message:'private-server-detail'}),{status:500,headers:{'Content-Type':'application/json'}})`);
  await search("Beograd");
  await waitFor("document.querySelector('#status').dataset.state === 'error'");
  assert.match(await content("#status"), /Nije moguće učitati/);
  assert.ok(!(await content("#status")).includes("private-server-detail"));
  log("simulated HTTP500: friendly error without internals");

  await evaluate(`(() => {
    window.__pending={};
    window.fetch=async(input)=>{
      const town=new URL(input).searchParams.get('town');
      return {ok:true,json:()=>new Promise(resolve=>window.__pending[town]=resolve)};
    };
  })()`);
  await search("Stari grad");
  await waitFor("Boolean(window.__pending['Stari grad'])");
  assert.match(await content("#status"), /Učitavanje/);
  await search("Novi grad");
  await waitFor("Boolean(window.__pending['Novi grad'])");
  await evaluate("window.__pending['Novi grad']({townLabel:'Noviji rezultat',chargers:[]})");
  await waitFor("document.querySelector('#result-title').textContent==='Rezultati za: Noviji rezultat'");
  await evaluate("window.__pending['Stari grad']({townLabel:'Zastareo rezultat',chargers:[]})");
  await new Promise((resolve) => setTimeout(resolve, 150));
  assert.equal(await content("#result-title"), "Rezultati za: Noviji rezultat");
  log("slow older JSON body cannot overwrite the newer result; loading state is visible");

  await send("Page.navigate", { url });
  await ready();
  await evaluate("document.querySelector('.leaflet-marker-icon').focus()");
  await send("Input.dispatchKeyEvent", { type: "keyDown", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 });
  await send("Input.dispatchKeyEvent", { type: "keyUp", key: "Enter", code: "Enter", windowsVirtualKeyCode: 13 });
  await waitFor("Boolean(document.querySelector('.charger-popup'))");
  assert.ok(await evaluate("document.querySelector('.charger-popup').textContent.includes('Broj priključaka')"));
  assert.ok(await evaluate("document.querySelector('.charger-popup').textContent.includes('Broj mesta')"));
  log("real marker opens popup with keyboard Enter");
  await send("Page.navigate", { url });
  await ready();
  await snapshot("desktop");

  await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  await send("Emulation.setTouchEmulationEnabled", { enabled: true });
  await send("Page.navigate", { url });
  await ready();
  assert.equal(await evaluate("document.documentElement.scrollWidth <= window.innerWidth"), true);
  assert.ok(await evaluate("document.querySelector('#town').getBoundingClientRect().height>=44"));
  assert.ok(await evaluate("document.querySelector('#search button').getBoundingClientRect().height>=44"));
  await search("Zemun", true);
  await ready();
  assert.equal(await content("#result-title"), "Rezultati za: Beograd");
  await snapshot("mobile");
  log("390px mobile layout: no horizontal overflow,44px controls and keyboard search");
  assert.ok(await evaluate("['Open Charge Map','OpenStreetMap','GeoNames'].every(name=>[...document.querySelectorAll('footer a')].some(a=>a.textContent===name))"));
  const remoteCalls = page.events.filter((event) => event.method === "Network.requestWillBeSent")
    .map((event) => event.params.request.url).filter((value) => value.includes("api.openchargemap.io"));
  assert.deepEqual(remoteCalls, []);
  log("footer attribution and no browser OCM API requests");
  console.log("browser verification complete");
} finally {
  page.close();
}
