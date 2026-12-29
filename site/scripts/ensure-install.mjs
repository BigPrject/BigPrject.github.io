/**
 * npm leaves out native binaries that do not support the Node *it* runs on. When the
 * system Node is old, that breaks Vite, even though this project carries its own Node.
 * npm runs this file with the project's Node, after an install and before dev or build;
 * if the toolchain does not load, it repeats the install with that Node.
 */
import { spawnSync } from 'node:child_process';

try {
  await import('astro/config');
  await import('vite');
} catch {
  console.log('Completing the installation with Node', process.version);
  const env = { ...process.env };
  delete env.npm_config_user_agent; // would report the outer Node to the inner npm
  const args = [process.env.npm_execpath, 'install', '--ignore-scripts', '--no-audit', '--no-fund'];
  const { status } = spawnSync(process.execPath, args, { stdio: 'inherit', env });
  process.exit(status ?? 1);
}
