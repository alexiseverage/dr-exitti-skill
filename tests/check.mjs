import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { lstatSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from 'yaml';

const root = resolve(import.meta.dirname, '..');
const source = join(root, 'skills', 'exitti');
const read = (file) => readFileSync(file, 'utf8');
const manifest = read(join(source, 'SKILL.md'));
const header = manifest.match(/^---\n([\s\S]*?)\n---\n/);
assert.ok(header, 'Missing SKILL.md frontmatter');
const skill = parse(header[1]);
assert.equal(skill.name, 'exitti');
assert.ok(skill.description.trim() && skill.description.length <= 1024);
assert.ok(!skill.metadata.internal, 'Exitti must be discoverable');
assert.equal(skill.license, 'MIT');
assert.equal(read(join(source, 'LICENSE')), read(join(root, 'LICENSE')));

const page = JSON.parse(read(join(root, 'skills.sh.json')));
assert.deepEqual(page.groupings.flatMap(group => group.skills), [skill.name]);
const agent = parse(read(join(source, 'agents/openai.yaml'))).interface;
assert.ok(agent.default_prompt.includes('$exitti'));
for (const file of [agent.icon_small, agent.icon_large]) {
  assert.ok(statSync(join(source, file)).isFile());
}

for (const path of ['README.md', 'SECURITY.md', 'CONTRIBUTING.md', 'skills/exitti/SKILL.md']) {
  const file = join(root, path);
  for (const [, link] of read(file).matchAll(/(?:\]\(|(?:href|src)=")([^")]+)/g)) {
    if (/^(?:https?:|#)/.test(link)) continue;
    statSync(resolve(dirname(file), link.split('#')[0]));
  }
}
const examples = JSON.parse(read(join(root, 'tests/evals/evals.json')));
assert.equal(examples.skill_name, skill.name);
assert.ok(examples.evals.length && examples.evals.every(test => test.prompt && test.assertions.length));
const queries = JSON.parse(read(join(root, 'tests/evals/trigger-queries.json')));
assert.deepEqual(new Set(queries.map(item => item.should_trigger)), new Set([true, false]));
console.log('Verified skill metadata, links and evaluation fixtures.');

const scratch = mkdtempSync(join(tmpdir(), 'exitti-'));
try {
  const home = join(scratch, 'home');
  const cwd = join(scratch, 'project');
  mkdirSync(home);
  mkdirSync(cwd);
  const env = {
    PATH: process.env.PATH, HOME: home, USERPROFILE: home, LANG: 'en_US.UTF-8',
    XDG_CONFIG_HOME: join(home, '.config'), XDG_STATE_HOME: join(home, '.local/state'),
    CODEX_HOME: join(home, '.codex'), CI: '1', NO_COLOR: '1',
    DO_NOT_TRACK: '1', DISABLE_TELEMETRY: '1',
  };
  const options = { env, cwd, encoding: 'utf8', timeout: 90_000 };
  const cli = fileURLToPath(import.meta.resolve('skills/bin/cli.mjs'));
  const add = (...args) => execFileSync(process.execPath, [cli, 'add', ...args], options);
  const listing = add(root, '--list');
  assert.match(listing, /Found 1 skill\b/);
  assert.match(listing, /\bexitti\b/);
  // Exercise the README command in a fresh home without Codex installed.
  add('-g', '-a', 'codex', '-y', root);

  const installed = join(home, '.agents/skills/exitti');
  assert.ok(lstatSync(installed).isDirectory(), 'Expected an independent install');
  const files = (dir) => readdirSync(dir, { recursive: true }).sort();
  assert.deepEqual(files(installed), files(source));
  for (const file of files(source)) {
    const copy = join(installed, file);
    assert.ok(!lstatSync(copy).isSymbolicLink(), file);
    if (statSync(copy).isFile()) {
      assert.ok(readFileSync(copy).equals(readFileSync(join(source, file))), file);
    }
  }
  const launcher = join(installed, 'scripts/exitti.py');
  const preview = execFileSync('python3', ['-I', launcher, 'preview', '--still'], options);
  assert.match(preview, /Dr\. Exitti/);
  console.log('Verified skills CLI discovery, installed files and offline preview.');

  execFileSync('python3', ['-I', join(root, 'tests/setup.py'), installed], { ...options, stdio: 'inherit' });
  console.log('Verified automatic setup, repeat installs, CLI selection and disconnect.');

  if (process.argv.includes('--terminal')) {
    const test = join(root, 'tests/verify.py');
    execFileSync('python3', ['-I', test, launcher], { ...options, stdio: 'inherit' });
    console.log('Passed terminal, session, shell and dialogue tests.');
  }
} finally {
  rmSync(scratch, { recursive: true, force: true });
}
