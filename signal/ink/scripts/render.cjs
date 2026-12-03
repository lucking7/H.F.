// Export source/*.svg to 128/ and 1024/ PNGs. Uses sharp when installed, else rsvg-convert.
// Both rasterise through librsvg, so either path yields the same pixels.
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const root = path.resolve(__dirname, '..');
let sharp = null;
try { sharp = require('sharp'); } catch { /* fall back to rsvg-convert */ }

(async () => {
  for (const name of fs.readdirSync(path.join(root, 'source')).filter(n => n.endsWith('.svg'))) {
    for (const size of [128, 1024]) {
      const input = path.join(root, 'source', name);
      const dir = path.join(root, String(size));
      fs.mkdirSync(dir, { recursive: true });
      const output = path.join(dir, name.replace('.svg', '.png'));
      if (sharp) await sharp(input).resize(size, size).png().toFile(output);
      else execFileSync('rsvg-convert', ['-w', String(size), '-h', String(size), '-o', output, input]);
    }
  }
  console.log(`rendered with ${sharp ? 'sharp' : 'rsvg-convert'}`);
})().catch(error => { console.error(error); process.exitCode = 1; });
