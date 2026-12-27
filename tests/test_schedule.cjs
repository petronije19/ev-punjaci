const assert = require("node:assert/strict");
const { test } = require("node:test");
const { readFileSync } = require("node:fs");
const { makeSchedule } = require("../scripts/sync-schedule.cjs");

for (const [value, expected] of [
  ["1", "rate(1 minute)"],
  ["5", "rate(5 minutes)"],
  ["60", "rate(60 minutes)"],
  ["01", "rate(1 minute)"],
]) {
  test(`schedule ${value} becomes ${expected}`, () => {
    assert.equal(makeSchedule(value), expected);
  });
}

for (const value of ["", "0", "-1", "1.5", "abc", " 5", "5 minutes", "1e2"]) {
  test(`invalid interval ${JSON.stringify(value)} stops configuration`, () => {
    assert.throws(() => makeSchedule(value), /SYNC_INTERVAL_MINUTES.*positive integer/);
  });
}

test("Serverless resolves the validated expression before deployment", () => {
  const configuration = readFileSync("serverless.yml", "utf8");
  assert.match(configuration, /\$\{file\(\.\/scripts\/sync-schedule\.cjs\):schedule\}/);
  assert.match(configuration, /rate: \$\{self:custom\.syncSchedule\}/);
});
