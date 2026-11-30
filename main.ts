import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Copy the pre-rendered poster into the grader's output directory.
// Pure Node standard library: nothing is installed and nothing is spawned.
const repoDir = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const posterPath = join(repoDir, "entry.png");
if (!existsSync(posterPath)) {
  throw new Error("entry.png missing from repo");
}
copyFileSync(posterPath, join(outDir, "entry.png"));
