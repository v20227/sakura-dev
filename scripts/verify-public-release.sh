#!/usr/bin/env sh
set -eu

TARGET_DIR="${1:-.}"

if [ ! -d "$TARGET_DIR" ]; then
  echo "Error: target directory not found: $TARGET_DIR" >&2
  exit 1
fi

node - "$TARGET_DIR" << 'NODE_EOF'
const fs = require('fs');
const path = require('path');

const root = path.resolve(process.argv[2]);
const errors = [];

function fail(msg) {
  errors.push(msg);
}

function exists(rel) {
  return fs.existsSync(path.join(root, rel));
}

function readText(rel) {
  return fs.readFileSync(path.join(root, rel), 'utf8');
}

const requiredFiles = [
  '.gitignore',
  'LICENSE',
  'README.md',
  'CHANGELOG.md',
  'CONTRIBUTING.md',
  'SECURITY.md',
  'CODE_OF_CONDUCT.md',
  'MIGRATION_GUIDE.md',
  '.codex-plugin/plugin.json',
  '.github/CODEOWNERS',
  '.github/PULL_REQUEST_TEMPLATE.md',
  '.github/ISSUE_TEMPLATE/bug_report.md',
  '.github/ISSUE_TEMPLATE/feature_request.md',
  'knowledge/OPERATING_MODEL.md',
  'adapters/README.md',
  'docs/DEVELOPMENT_REPORT.md',
  'docs/COMPATIBILITY.md',
  'docs/PUBLIC_VERIFICATION.md',
  'docs/RELEASE_PROCESS.md',
  'examples/marketplace.json',
  'templates/lite/AGENTS.md',
  'templates/lite/WORK.md',
  'templates/full/ARCHITECTURE.md',
  'templates/full/RELEASE.md',
  'scripts/build-public-release.sh',
  'scripts/verify-public-release.sh',
  'scripts/test-release-scripts.sh'
];

for (const f of requiredFiles) {
  if (!exists(f)) fail(`Missing required file: ${f}`);
}

let displayVersion = null;
if (exists('.codex-plugin/plugin.json')) {
  try {
    const manifest = JSON.parse(readText('.codex-plugin/plugin.json'));
    if (manifest.name !== 'sakura-dev') {
      fail(`plugin.json name must be "sakura-dev", got "${manifest.name}"`);
    }
    if (manifest.skills !== './skills/') {
      fail(`plugin.json skills must be "./skills/", got "${manifest.skills}"`);
    }
    const verMatch = /^(\d+\.\d{3}\.\d{2})\+codex\.\d{14}$/.exec(manifest.version || '');
    if (!verMatch) {
      fail(`plugin.json version invalid format: "${manifest.version}"`);
    } else {
      displayVersion = verMatch[1];
    }
  } catch (e) {
    fail(`Invalid JSON in .codex-plugin/plugin.json: ${e.message}`);
  }
}

if (displayVersion) {
  for (const doc of ['README.md', 'CHANGELOG.md', 'docs/DEVELOPMENT_REPORT.md']) {
    if (exists(doc) && !readText(doc).includes(displayVersion)) {
      fail(`${doc} does not contain display version ${displayVersion}`);
    }
  }
  if (exists('examples/marketplace.json')) {
    try {
      const mp = JSON.parse(readText('examples/marketplace.json'));
      const entry = (mp.plugins || []).find((p) => p.name === 'sakura-dev');
      if (!entry || !entry.source) {
        fail('examples/marketplace.json missing sakura-dev plugin entry');
      } else {
        const expectedRef = `v${displayVersion}`;
        if (entry.source.ref !== expectedRef) {
          fail(`examples/marketplace.json ref "${entry.source.ref}" !== "${expectedRef}"`);
        }
        if (entry.source.url !== 'https://github.com/v20227/using-sakura-dev.git') {
          fail(`examples/marketplace.json unexpected url: ${entry.source.url}`);
        }
      }
    } catch (e) {
      fail(`Invalid JSON in examples/marketplace.json: ${e.message}`);
    }
  }
}

const requiredCoreSkills = ['sakura-dev', 'sakura-scope', 'sakura-build', 'sakura-fix'];
const skillsRoot = path.join(root, 'skills');
const foundSkills = [];

if (!fs.existsSync(skillsRoot)) {
  fail('Missing skills/ directory');
} else {
  for (const entry of fs.readdirSync(skillsRoot, { withFileTypes: true })) {
    if (!entry.isDirectory()) {
      fail(`Unexpected non-directory in skills/: ${entry.name}`);
      continue;
    }
    const skillName = entry.name;
    foundSkills.push(skillName);
    const skillFile = path.join('skills', skillName, 'SKILL.md');
    if (!exists(skillFile)) {
      fail(`Missing ${skillFile}`);
      continue;
    }
    const content = readText(skillFile);
    const fmMatch = /^---\n([\s\S]*?)\n---/.exec(content);
    if (!fmMatch) {
      fail(`${skillFile} missing YAML frontmatter`);
    } else {
      const fm = fmMatch[1];
      const nameMatch = /^name:\s*(.+)$/m.exec(fm);
      const descMatch = /^description:\s*(.+)$/m.exec(fm);
      if (!nameMatch || nameMatch[1].trim() !== skillName) {
        fail(`${skillFile} frontmatter name must match folder "${skillName}"`);
      }
      if (!descMatch || descMatch[1].trim().length < 10) {
        fail(`${skillFile} frontmatter description is missing or too short`);
      }
    }
  }
  for (const core of requiredCoreSkills) {
    if (!foundSkills.includes(core)) {
      fail(`Missing required core skill: skills/${core}`);
    }
  }
}

const allowedPatterns = [
  /^\.gitignore$/,
  /^(README|CHANGELOG|CONTRIBUTING|SECURITY|CODE_OF_CONDUCT|MIGRATION_GUIDE)\.md$/,
  /^LICENSE$/,
  /^\.codex-plugin\/plugin\.json$/,
  /^\.github\/(CODEOWNERS|PULL_REQUEST_TEMPLATE\.md|ISSUE_TEMPLATE\/[^/]+\.md)$/,
  /^examples\/marketplace\.json$/,
  /^scripts\/(build|verify|test)-.+\.sh$/,
  /^(knowledge|docs|adapters)\/[^/]+\.md$/,
  /^templates\/(lite|full)\/[^/]+\.md$/,
  /^skills\/[a-z0-9-]+\/SKILL\.md$/,
  /^skills\/[a-z0-9-]+\/references\/[a-z0-9-]+\.md$/
];

const secretPatterns = [
  /ghp_[A-Za-z0-9]{20,}/,
  /github_pat_[A-Za-z0-9_]{20,}/,
  /sk-[A-Za-z0-9]{20,}/,
  /-----BEGIN [A-Z ]*PRIVATE KEY-----/
];

function walk(dir, relBase = '') {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name === '.git') continue;
    const rel = relBase ? `${relBase}/${entry.name}` : entry.name;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walk(full, rel);
    } else {
      const allowed = allowedPatterns.some((re) => re.test(rel));
      if (!allowed) {
        fail(`File outside public release whitelist: ${rel}`);
      }
      if (rel !== 'scripts/verify-public-release.sh' && rel !== 'scripts/test-release-scripts.sh') {
        const text = fs.readFileSync(full, 'utf8');
        for (const sre of secretPatterns) {
          if (sre.test(text)) {
            fail(`Potential secret matched in ${rel}: ${sre}`);
          }
        }
      }
    }
  }
}

walk(root);

if (errors.length > 0) {
  console.error('VERIFICATION FAILED:');
  for (const e of errors) console.error('  - ' + e);
  process.exit(1);
}

console.log(`PASS: verified ${foundSkills.length} skills (${foundSkills.sort().join(', ')}) at version ${displayVersion}`);
NODE_EOF
