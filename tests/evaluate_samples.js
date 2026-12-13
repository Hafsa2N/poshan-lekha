const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1400, height: 1000 } });
  const errs=[]; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + require('path').resolve(__dirname,'../dist/PoshanLekha_Demo.html'));
  for (const pg of ['P1','P2','P3','P4','P5','P6']) { await p.selectOption('#page', pg); await p.click('#sample'); await p.waitForTimeout(2500);
    console.log(pg, (await p.textContent('#sum')).split('Everything')[0]); }
  await p.selectOption('#page','P1'); await p.click('#sample'); await p.waitForTimeout(2500);
  await p.screenshot({ path: 'shot_scan.png', fullPage: true });
  await p.click('nav button[data-tab=results]'); await p.waitForTimeout(400);
  console.log(await p.evaluate(()=>document.getElementById('eval').innerText)); await p.click('#evalTyped'); console.log(await p.evaluate(()=>document.getElementById('evalT').innerText));
  await p.screenshot({ path: 'shot_results.png', fullPage: true }); console.log('ERRS',errs); await b.close(); })();
