#!/usr/bin/env node
/**
 * NOVIUM PACK INSTALLER
 * Reads novium.json for skill packs, links agent mirrors, installs hooks,
 * sets up the memory store. Modeled on gskills' install.mjs and gstack's ./setup.
 *
 * Usage:
 *   node bin/install.mjs                      # default pack (core)
 *   node bin/install.mjs --pack design,release
 *   node bin/install.mjs --hooks              # install ~/.claude/settings.json hooks
 *   node bin/install.mjs --all                # every pack + hooks + memory
 */
import { existsSync, mkdirSync, writeFileSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { execSync } from "node:child_process";

const ROOT = process.cwd();
const NOVIUM_JSON = join(ROOT, "novium.json");
const SKILL_HARNESS = join(ROOT, ".skill", "skill_harness.py");
const INSTALL_HOOKS = join(ROOT, "bin", "install-hooks.py");

const novium = JSON.parse(readFileSync(NOVIUM_JSON, "utf8"));
const SKILLS_CFG = (novium.ecosystem || {}).skills || {};
const PACKS = SKILLS_CFG.packs || ["core"];
const CORE = SKILLS_CFG.core || [];
const SPECIALISTS = SKILLS_CFG.specialists || [];
const OPT_IN = SKILLS_CFG.opt_in || [];

const ALL_SKILLS = [...CORE, ...SPECIALISTS, ...OPT_IN];

let packArg = null;
let installHooks = false;
let allMode = false;

for (let i = 2; i < process.argv.length; i++) {
  const a = process.argv[i];
  if (a === "--pack" && process.argv[i + 1]) { packArg = process.argv[++i].split(","); }
  else if (a === "--hooks") installHooks = true;
  else if (a === "--all") { allMode = true; packArg = [...PACKS]; installHooks = true; }
  else if (a === "--help" || a === "-h") {
    console.log("Usage: node bin/install.mjs [--pack <pack1,pack2>] [--hooks] [--all]");
    console.log("Packs:", PACKS.join(", "));
    process.exit(0);
  }
}

const IS_WIN = process.platform === "win32";
const PY = IS_WIN ? "py" : "python";

function run(cmd) {
  try {
    execSync(cmd, { stdio: "inherit", cwd: ROOT });
  } catch (e) {
    console.error("✗ command failed:", cmd);
    process.exit(1);
  }
}

function resolvePacks(packs) {
  const skills = new Set(CORE);
  for (const p of packs) {
    if (!PACKS.includes(p)) {
      console.warn(`⚠ unknown pack: ${p}`);
      continue;
    }
    // pack -> skills mapping (conventional: pack name maps to specialist subset)
    const packSkills = {
      core: CORE,
      design: ["ceo-review", "eng-review"],
      release: ["ship", "review"],
      ops: ["qa", "qa-only"],
      "dev-tools": ["plan", "delegate"],
      gbrain: ["memory", "context-save", "context-restore"],
      full: ALL_SKILLS,
    }[p] || [];
    for (const s of packSkills) skills.add(s);
  }
  return [...skills];
}

const packs = allMode ? [...PACKS] : (packArg || ["core"]);
const skills = resolvePacks(packs);

console.log(`Novium Skill System installer v${novium.version}`);
console.log(`Packs: ${packs.join(", ")}`);
console.log(`Skills: ${skills.join(", ")}`);

// 1. Sync agent mirrors (core operator skill + router + levels + guard + context-bill + creed + memory)
run(`${PY} "${SKILL_HARNESS}" --sync --detect`);

// 2. Install hooks if requested
if (installHooks) {
  run(`${PY} "${INSTALL_HOOKS}"`);
}

// 3. Set up memory store
const memDir = join(ROOT, ".novium", "memory");
mkdirSync(memDir, { recursive: true });
const files = {
  "index.md": "# Novium Memory Index\n\nAuto-generated. Do not edit by hand.\n",
  "decisions.md": "# Novium Decisions\n\nDated decision log. Append-only.\n",
  "learnings.md": "# Novium Learnings\n\nPatterns that worked / didn't. Append-only.\n",
};
for (const [name, content] of Object.entries(files)) {
  const p = join(memDir, name);
  if (!existsSync(p)) writeFileSync(p, content, "utf8");
}
console.log(`✓ memory store ready: .novium/memory/`);

console.log(`\n✓ install complete. Skills active: ${skills.join(", ")}`);
console.log(`  Run: ${PY} .skill/skill_harness.py --provider mock --cache -v   (validate)`);
console.log(`  Run: ${PY} .skill/skill_harness.py --sync --detect               (refresh mirrors)`);
