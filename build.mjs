import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { cpSync, mkdirSync, mkdtempSync, renameSync, rmSync, symlinkSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const upstream = path.join(root, 'node_modules/@microsoft/inshellisense');
const staging = mkdtempSync(path.join(root, '.rex-build-'));
try {
  cpSync(path.join(upstream, 'src'), path.join(staging, 'src'), { recursive: true });
  execFileSync('patch', ['-f', '-p1', '-i', path.join(root, 'popup/inshellisense.patch')], { cwd: staging, stdio: 'inherit' });
  cpSync(path.join(root, 'popup/panel.ts'), path.join(staging, 'src/ui/panel.ts'));
  cpSync(path.join(root, 'popup/gitBranches.ts'), path.join(staging, 'src/runtime/gitBranches.ts'));
  cpSync(path.join(root, 'popup/entry.ts'), path.join(staging, 'src/entry.ts'));
  await build({
    entryPoints: [path.join(staging, 'src/entry.ts')],
    outfile: path.join(staging, 'terminal.mjs'),
    platform: 'node', format: 'esm', target: 'node22', bundle: true, packages: 'external',
  });
  const dist = path.join(root, 'dist');
  mkdirSync(dist, { recursive: true });
  // Finder-launched Rex may have a different PATH from the build shell.
  symlinkSync(process.execPath, path.join(staging, 'node'));
  renameSync(path.join(staging, 'node'), path.join(dist, 'node'));
  renameSync(path.join(staging, 'terminal.mjs'), path.join(dist, 'terminal.mjs'));
} finally {
  rmSync(staging, { recursive: true, force: true });
}
