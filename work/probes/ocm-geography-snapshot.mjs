// One research download; never logs credentials, headers or raw exceptions.
import { writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
const report = { fetchedAt: new Date().toISOString(), url: 'https://api.openchargemap.io/v3/poi/', countrycode: 'RS', maxresults: 10000 };
try {
  process.loadEnvFile('.env');
  if (!process.env.OCM_API_KEY || process.env.OCM_API_KEY === 'your-key-here') throw new Error();
  const url = new URL(report.url);
  for (const [key, value] of Object.entries({ countrycode: 'RS', maxresults: 10000, compact: true, verbose: false })) url.searchParams.set(key, value);
  const response = await fetch(url, { headers: { 'X-API-Key': process.env.OCM_API_KEY, 'User-Agent': 'ev-chargers-matf-research/1.0', Accept: 'application/json' }, signal: AbortSignal.timeout(45000), redirect: 'error' });
  report.status = response.status;
  if (!response.ok) throw new Error();
  const data = await response.json();
  if (!Array.isArray(data) || data.length === 0 || data.length >= 10000) throw new Error();
  const ids = new Set(data.map((r) => String(r.ID)));
  report.rawCount = data.length;
  report.uniqueIds = ids.size;
  report.idSetSha256 = createHash('sha256').update([...ids].sort().join('\n')).digest('hex');
  report.records = data.map((r) => ({ id: r.ID, title: r.AddressInfo?.Title ?? null, town: r.AddressInfo?.Town ?? null, latitude: r.AddressInfo?.Latitude ?? null, longitude: r.AddressInfo?.Longitude ?? null }));
  await writeFile('work/evidence/2026-12-26-24-geography-snapshot.json', JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
  console.log(JSON.stringify({ status: report.status, rawCount: report.rawCount, uniqueIds: report.uniqueIds, idSetSha256: report.idSetSha256, output: 'work/evidence/2026-12-26-24-geography-snapshot.json' }, null, 2));
} catch {
  console.log(JSON.stringify({ status: report.status ?? null, error: 'Research download failed; no secret or raw exception is logged.' }));
  process.exitCode = 1;
}
