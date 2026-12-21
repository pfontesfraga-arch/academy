const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1600,height:1200}});
  const shots = JSON.parse(process.argv[2]);
  for (const [qs, out] of shots) {
    await p.goto('http://localhost:8765/index.html?' + qs);
    await p.waitForFunction('window.DONE === true', null, {timeout: 120000});
    require('fs').writeFileSync(out + '.json', JSON.stringify(await p.evaluate('window.POS')));
    await p.screenshot({path: out});
  }
  await b.close();
})();
