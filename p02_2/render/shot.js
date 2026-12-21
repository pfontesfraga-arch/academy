// Captura headless (Playwright + Chromium) das vistas pedidas: node shot.js '[["query", "saida.png"], ...]'
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1600,height:1200}});
  p.on('console', m => { if (m.type() === 'error') console.error('[página]', m.text()); });
  for (const [qs, out] of JSON.parse(process.argv[2])) {
    await p.goto('http://localhost:8766/studio.html?' + qs);
    await p.waitForFunction('window.DONE === true', null, {timeout: 180000});
    console.log(out, JSON.stringify(await p.evaluate('window.BBOX')));
    await p.screenshot({path: out});
  }
  await b.close();
})();
