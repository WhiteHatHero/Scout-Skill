#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const script = fileURLToPath(new URL('../src/scout.py', import.meta.url));
const python = process.env.SCOUT_PYTHON || 'python3';
const result = spawnSync(python, [script, ...process.argv.slice(2)], { stdio: 'inherit' });
if (result.error) {
  console.error(`Scout needs Python 3.10 or newer: ${result.error.message}`);
  process.exit(1);
}
process.exit(result.status ?? 1);
