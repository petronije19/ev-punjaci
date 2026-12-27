import assert from "node:assert/strict";
import { test } from "node:test";
import { connectionFields } from "../web/charger-view.js";

for (const [connection, expected] of [
  [{ type: "Type 2", powerKw: 22, quantity: 2 }, [["Tip konektora", "Type 2"], ["Snaga", "22 kW"], ["Količina", "2"]]],
  [{ type: "", powerKw: 0, quantity: 0 }, [["Tip konektora", "N/A"], ["Snaga", "0 kW"], ["Količina", "0"]]],
  [{}, [["Tip konektora", "N/A"], ["Snaga", "N/A"], ["Količina", "N/A"]]],
]) {
  test(`connection fields preserve missing versus zero: ${JSON.stringify(connection)}`, () => {
    assert.deepEqual(connectionFields(connection), expected);
  });
}
