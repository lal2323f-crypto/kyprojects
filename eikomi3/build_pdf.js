// 使い方: node eikomi3/build_pdf.js eikomi3/kai2_sheet.html "eikomi3/英コⅢ_小テスト2_書き込みまとめ.pdf"
const {chromium} = require('playwright');
const path = require('path');
(async () => {
  const [src, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.resolve(src));
  await p.pdf({path: out, format: 'A4', printBackground: true});
  await b.close();
})();
