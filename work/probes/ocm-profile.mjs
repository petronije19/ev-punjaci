// Research probe only. Never prints credentials, HTTP headers or raw responses.
import { writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';

const limits = [10000, 20000];
const reportPath = 'work/evidence/2026-12-26-18-ocm-profile.json';
const report = { startedAt: new Date().toISOString(), countrycode: 'RS', limits, requests: [] };
const validCount = (value) => Number.isInteger(value) && value >= 0;
const digest = (ids) => createHash('sha256').update([...ids].sort().join('\n')).digest('hex');

async function fetchSample(limit) {
  const url = new URL('https://api.openchargemap.io/v3/poi/');
  for (const [key, value] of Object.entries({ countrycode: 'RS', maxresults: limit, compact: true, verbose: false })) {
    url.searchParams.set(key, value);
  }
  const started = Date.now();
  const response = await fetch(url, {
    headers: { 'X-API-Key': process.env.OCM_API_KEY, 'User-Agent': 'ev-chargers-matf-research/1.0', Accept: 'application/json' },
    signal: AbortSignal.timeout(45000), redirect: 'error',
  });
  const info = { limit, status: response.status, durationMs: Date.now() - started };
  report.requests.push(info);
  if (!response.ok) throw new Error('HTTP failure');
  const data = await response.json();
  if (!Array.isArray(data)) throw new Error('Unexpected payload');
  const ids = new Set();
  let invalidIds = 0;
  for (const item of data) {
    if (!Number.isSafeInteger(item?.ID) || item.ID <= 0) invalidIds++;
    else ids.add(String(item.ID));
  }
  Object.assign(info, {
    rawCount: data.length, uniqueIds: ids.size, invalidIds,
    duplicates: data.length - invalidIds - ids.size,
    atLimit: data.length >= limit, idSetSha256: digest(ids),
  });
  return { data, ids, info };
}

try {
  process.loadEnvFile('.env'); // Local process loads it; contents never enter agent output.
  if (!process.env.OCM_API_KEY || process.env.OCM_API_KEY === 'your-key-here') throw new Error('Missing credential');
  const first = await fetchSample(limits[0]);
  const second = await fetchSample(limits[1]);
  const onlyFirst = [...first.ids].filter((id) => !second.ids.has(id));
  const onlySecond = [...second.ids].filter((id) => !first.ids.has(id));
  report.comparison = {
    sameIds: onlyFirst.length === 0 && onlySecond.length === 0,
    onlyFirst: onlyFirst.sort(), onlySecond: onlySecond.sort(),
    observedComplete: first.ids.size > 0 && second.ids.size > 0 && !first.info.atLimit && !second.info.atLimit &&
      first.info.invalidIds === 0 && second.info.invalidIds === 0 && onlyFirst.length === 0 && onlySecond.length === 0,
    meaning: 'Empirical agreement of two sufficiently large limits, not an absolute upstream completeness guarantee.',
  };
  const unique = new Map(second.data.filter((item) => Number.isSafeInteger(item?.ID) && item.ID > 0).map((item) => [String(item.ID), item]));
  const stats = {
    chargers: unique.size, completeQuantity: 0, partialQuantity: 0, noValidQuantity: 0,
    numberOfPoints: 0, both: 0, different: 0, same: 0,
    missingTown: 0, malformedTown: 0, noAddressInfo: 0,
    invalidCoordinates: 0, countryIds: {}, townsWithDj: {},
    differences: [],
  };
  for (const [id, item] of unique) {
    const connections = Array.isArray(item.Connections) ? item.Connections : [];
    const quantities = connections.filter((c) => validCount(c?.Quantity));
    const full = connections.length > 0 && quantities.length === connections.length;
    if (full) stats.completeQuantity++;
    else if (quantities.length > 0) stats.partialQuantity++;
    else stats.noValidQuantity++;
    const points = validCount(item.NumberOfPoints);
    if (points) stats.numberOfPoints++;
    if (full && points) {
      stats.both++;
      const sum = quantities.reduce((total, c) => total + c.Quantity, 0);
      if (sum === item.NumberOfPoints) stats.same++;
      else {
        stats.different++;
        if (stats.differences.length < 10) stats.differences.push({ id, quantitySum: sum, numberOfPoints: item.NumberOfPoints });
      }
    }
    const address = item.AddressInfo;
    if (!address || typeof address !== 'object' || Array.isArray(address)) stats.noAddressInfo++;
    const town = address?.Town;
    if (town == null || (typeof town === 'string' && town.trim() === '')) stats.missingTown++;
    else if (typeof town !== 'string') stats.malformedTown++;
    else if (/[đĐђЂ]/u.test(town)) stats.townsWithDj[town] = (stats.townsWithDj[town] ?? 0) + 1;
    const lat = address?.Latitude, lon = address?.Longitude;
    if (typeof lat !== 'number' || typeof lon !== 'number' || !Number.isFinite(lat) || !Number.isFinite(lon) || lat < -90 || lat > 90 || lon < -180 || lon > 180) stats.invalidCoordinates++;
    const country = String(address?.CountryID ?? 'missing');
    stats.countryIds[country] = (stats.countryIds[country] ?? 0) + 1;
  }
  report.statistics = stats;
  report.completedAt = new Date().toISOString();
  await writeFile(reportPath, JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
  console.log(JSON.stringify(report, null, 2));
  if (!report.comparison.observedComplete) process.exitCode = 2;
} catch {
  report.error = 'Probe failed; no credentials or raw error details are logged. Inspect status/count metadata above.';
  await writeFile(reportPath, JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
  console.log(JSON.stringify(report, null, 2));
  process.exitCode = 1;
}
