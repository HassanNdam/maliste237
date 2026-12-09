// node branding/src/og_render.js <dossier node_modules contenant @resvg/resvg-js>
const path = require('path'), fs = require('fs');
const { Resvg } = require(path.join(process.argv[2], '@resvg/resvg-js'));
const root = path.join(__dirname, '..', '..');
const svg = fs.readFileSync(path.join(root, 'branding/og/og-image.svg'), 'utf8');
const r = new Resvg(svg, { font: { fontFiles: [path.join(__dirname, 'Parkinsans-Bold.ttf')], loadSystemFonts: false, defaultFontFamily: 'Parkinsans' }, fitTo: { mode: 'width', value: 1200 } });
fs.writeFileSync(path.join(root, 'branding/og/og-image.png'), r.render().asPng());
console.log('og-image.png');
