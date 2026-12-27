import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import {
  countMessage, valueLabel, verificationLabel, safeProviderUrl,
} from "../web/charger-view.js";

for (const [count, expected] of [
  [0, "Prikazano 0 punjača"], [1, "Prikazan 1 punjač"],
  [2, "Prikazana 2 punjača"], [5, "Prikazano 5 punjača"],
  [21, "Prikazan 21 punjač"], [11, "Prikazano 11 punjača"],
  [12, "Prikazano 12 punjača"], [22, "Prikazana 22 punjača"],
  [111, "Prikazano 111 punjača"],
]) {
  test(`Serbian count agreement for ${count}`, () => {
    assert.equal(countMessage(count), expected);
  });
}

for (const value of [null, undefined, "", "   "]) {
  test(`missing value ${JSON.stringify(value)} is N/A`, () => {
    assert.equal(valueLabel(value), "N/A");
  });
}

test("zero is known and false verification is Ne", () => {
  assert.equal(valueLabel(0), "0");
  assert.equal(verificationLabel(false), "Ne");
  assert.equal(verificationLabel(true), "Da");
  assert.equal(verificationLabel(null), "N/A");
});

for (const value of [
  "javascript:alert(1)", "data:text/html,hello", "ftp://example.org",
  "//example.org", "not a url", "https://", null,
]) {
  test(`unsafe provider value ${JSON.stringify(value)} is not a link`, () => {
    assert.equal(safeProviderUrl(value), null);
  });
}

for (const value of ["http://example.org/", "https://example.org/path"]) {
  test(`safe provider link ${value} is preserved`, () => {
    assert.equal(safeProviderUrl(value), value);
  });
}

test("search has a visible label and live feedback without a build step", () => {
  const html = readFileSync("web/index.html", "utf8");
  assert.match(html, /<label[^>]*for="town"[^>]*>Grad<\/label>/);
  assert.match(html, /role="status"/);
  assert.match(html, /id="result-title"/);
  assert.match(html, /type="module"[^>]*src="app.js"/);
});
