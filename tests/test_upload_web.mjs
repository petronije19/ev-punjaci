import assert from "node:assert/strict";
import { test } from "node:test";
import { mkdtemp, mkdir, writeFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { contentTypeFor, uploadWebsite } from "../scripts/upload-web.js";

for (const [filename, expected] of [
  ["index.html", "text/html; charset=utf-8"],
  ["style.css", "text/css; charset=utf-8"],
  ["app.js", "text/javascript; charset=utf-8"],
  ["data.json", "application/json; charset=utf-8"],
  ["icon.svg", "image/svg+xml"], ["tile.png", "image/png"],
]) {
  test(`correct ContentType for ${filename}`, () => {
    assert.equal(contentTypeFor(filename), expected);
  });
}

test("upload recurses into web assets and excludes hidden local files", async () => {
  const root = await mkdtemp(join(tmpdir(), "ev-upload-"));
  try {
    await mkdir(join(root, "icons"));
    await writeFile(join(root, "index.html"), "<h1>map</h1>");
    await writeFile(join(root, "icons/pin.svg"), "<svg></svg>");
    await writeFile(join(root, ".env"), "unit-test-placeholder");
    const commands = [];
    const client = { send: async (command) => commands.push(command.input) };
    await uploadWebsite(client, "ev-chargers-web-local", root);
    assert.deepEqual(commands.map((c) => c.Key).sort(), ["icons/pin.svg", "index.html"]);
    assert.ok(commands.every((c) => c.Bucket === "ev-chargers-web-local"));
    assert.equal(commands.find((c) => c.Key === "index.html").Body.toString(), "<h1>map</h1>");
    assert.equal(commands.find((c) => c.Key === "index.html").ContentType, "text/html; charset=utf-8");
  } finally {
    await rm(root, { recursive: true, force: true });
  }
});

test("upload failure stays visible", async () => {
  const client = { send: async () => { throw new Error("upload failed"); } };
  await assert.rejects(uploadWebsite(client, "ev-chargers-web-local", "web"), /upload failed/);
});
