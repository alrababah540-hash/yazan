#!/usr/bin/env node
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { resolve, join, dirname, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const errors = [];
for (const file of ['SKILL.md', 'README.md', 'LICENSE', '.gitignore']) {
  if (!existsSync(join(root, file))) errors.push(`Missing ${file}`);
}
if (existsSync(join(root, 'SKILL.md'))) {
  const skill = readFileSync(join(root, 'SKILL.md'), 'utf8');
  const front = skill.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)?.[1];
  if (!front) errors.push('Missing YAML frontmatter');
  else {
    const name = front.match(/^name:\s*(.+)$/m)?.[1]?.trim();
    const description = front.match(/^description:\s*(.+)$/m)?.[1]?.trim();
    if (!name || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(name) || name.length > 63) errors.push('Invalid skill name');
    if (!description) errors.push('Missing description');
  }
}
function inspect(dir) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    if (['.git', 'node_modules'].includes(entry.name)) continue;
    const file = join(dir, entry.name);
    if (entry.isDirectory()) inspect(file);
    else if (entry.name.endsWith('.md')) {
      const text = readFileSync(file, 'utf8');
      for (const match of text.matchAll(/\]\(([^)]+)\)/g)) {
        const link = match[1];
        if (/^(?:[a-z][a-z0-9+.-]*:|#)/i.test(link)) continue;
        const target = link.split('#')[0];
        if (target && !existsSync(resolve(dirname(file), target))) errors.push(`${relative(root, file)}: missing link ${target}`);
      }
    }
  }
}
inspect(root);
if (errors.length) {
  console.error(errors.join('\n'));
  process.exit(1);
}
console.log('OK: skill package structure and local links. Blender behavior is not tested.');
