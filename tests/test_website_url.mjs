import assert from "node:assert/strict";
import { test } from "node:test";
import * as upload from "../scripts/upload-web.js";

test("local website address names index.html instead of MiniStack's bucket listing", () => {
  assert.equal(typeof upload.buildWebsiteUrl, "function");
  assert.equal(
    upload.buildWebsiteUrl("http://abc123.execute-api.localhost:4566"),
    "http://ev-chargers-web-local.s3-website.localhost:4566/index.html?api=http%3A%2F%2Fabc123.execute-api.localhost%3A4566",
  );
});
