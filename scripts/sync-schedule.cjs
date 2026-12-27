// Serverless resolves this before deployment, including calls through bin/sls.
function makeSchedule(value) {
  if (!/^[0-9]+$/.test(value) || BigInt(value) <= 0n) {
    throw new Error("SYNC_INTERVAL_MINUTES must be a positive integer (1, 5, 60).");
  }
  const minutes = BigInt(value).toString();
  return `rate(${minutes} ${minutes === "1" ? "minute" : "minutes"})`;
}

module.exports = {
  makeSchedule,
  schedule: () => makeSchedule(process.env.SYNC_INTERVAL_MINUTES ?? "60"),
};
