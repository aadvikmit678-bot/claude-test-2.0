// Render check stills of the Remotion edit: node scripts/stills.mjs <out dir> <frame> [<frame> ...]
// Bundles once, reuses one browser for every frame.
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition, openBrowser} from '@remotion/renderer';
import path from 'node:path';
import fs from 'node:fs';

const [out, ...frames] = process.argv.slice(2);
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.join(root, 'src/index.ts'), rspack: true});
const browser = await openBrowser('chrome');
const composition = await selectComposition({serveUrl, id: 'AshtonInsider', puppeteerInstance: browser});
for (const f of frames.map(Number)) {
  const t0 = performance.now();
  await renderStill({composition, serveUrl, frame: f, output: path.join(out, `f${String(f).padStart(4, '0')}.png`), puppeteerInstance: browser, imageFormat: 'png'});
  console.log(`frame ${f}  ${Math.round(performance.now() - t0)} ms`);
}
await browser.close({silent: true});
