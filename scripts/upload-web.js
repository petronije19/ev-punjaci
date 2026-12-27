import { S3Client, PutObjectCommand } from "@aws-sdk/client-s3";
import { execFileSync } from "node:child_process";
import { readdir, readFile } from "node:fs/promises";
import { extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const BUCKET = "ev-chargers-web-local";

export function contentTypeFor(filename) {
  return {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
  }[extname(filename).toLowerCase()] ?? "application/octet-stream";
}

export async function uploadWebsite(client, bucket, root, prefix = "") {
  const uploaded = [];
  const entries = await readdir(root, { withFileTypes: true });
  entries.sort((a, b) => a.name.localeCompare(b.name));
  for (const entry of entries) {
    // Hidden local files and symlinks must never turn into public website files.
    if (entry.name.startsWith(".") || entry.isSymbolicLink()) continue;
    const path = join(root, entry.name);
    const key = prefix + entry.name;
    if (entry.isDirectory()) {
      uploaded.push(...await uploadWebsite(client, bucket, path, key + "/"));
    } else if (entry.isFile()) {
      await client.send(new PutObjectCommand({
        Bucket: bucket, Key: key, Body: await readFile(path),
        ContentType: contentTypeFor(entry.name), CacheControl: "no-cache",
      }));
      uploaded.push(key);
    }
  }
  return uploaded;
}

export function buildWebsiteUrl(api) {
  // MiniStack routes the bare bucket root to its REST listing, not the index.
  return `http://${BUCKET}.s3-website.localhost:4566/index.html?api=${encodeURIComponent(api)}`;
}

function websiteUrl() {
  // Reuse the pinned course CLI instead of adding another AWS SDK dependency.
  const info = execFileSync("./node_modules/.bin/serverless", [
    "info", "--stage", "local",
  ], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  const match = info.match(
    /https?:\/\/([a-z0-9]+)\.execute-api\.localhost(?:\.localstack\.cloud)?:4566/,
  );
  if (!match) throw new Error("Local HTTP API was not found");
  const api = `http://${match[1]}.execute-api.localhost:4566`;
  return buildWebsiteUrl(api);
}

async function main() {
  const url = websiteUrl();
  if (!process.argv.includes("--url")) {
    const client = new S3Client({
      region: process.env.AWS_REGION ?? "us-east-1",
      endpoint: process.env.AWS_ENDPOINT_URL ?? "http://localhost:4566",
      credentials: { accessKeyId: "test", secretAccessKey: "test" },
      forcePathStyle: true,
    });
    const uploaded = await uploadWebsite(client, BUCKET, "web");
    console.log(`Postavljeno ${uploaded.length} fajlova: ${uploaded.join(", ")}`);
  }
  console.log(url);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  main().catch((error) => {
    console.error(`Postavljanje stranice nije uspelo (${error.name}). Proverite MiniStack i deploy.`);
    process.exitCode = 1;
  });
}
