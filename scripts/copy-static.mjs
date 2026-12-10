import { copyFile, cp, mkdir, readdir } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { join } from "node:path";

const root = fileURLToPath(new URL("../", import.meta.url));
const out = fileURLToPath(new URL("../dist/", import.meta.url));
const entries = await readdir(root, { withFileTypes: true });
const excluded = new Set([
  "index.html",
  "webp-to-png.html",
  "how-to-make-png-background-transparent.html",
  "png-to-jpg.html",
  "png-to-webp.html",
  "png-white-background.html",
  "convert-multiple-webp-to-png.html",
  "webp-to-jpg.html",
  "remove-c2pa.html",
  // Internal docs and build tooling: producing these into dist/ publishes
  // DESIGN.md, PRODUCT.md and the build scripts to the live site.
  "DESIGN.md",
  "PRODUCT.md",
  "README.md",
  "scripts",
  "node_modules",
  "dist",
  "zh",
  ".git",
  "src",
  "package.json",
  "package-lock.json",
  "tsconfig.json",
  "vite.config.ts",
  "script.js",
]);

await mkdir(out, { recursive: true });
for (const entry of entries) {
  if (excluded.has(entry.name)) continue;
  const source = join(root, entry.name);
  const target = join(out, entry.name);
  if (entry.isDirectory()) await cp(source, target, { recursive: true });
  else await copyFile(source, target);
}
