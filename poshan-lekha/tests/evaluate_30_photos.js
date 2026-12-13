const { chromium } = require('playwright'); const fs=require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + require('path').resolve(__dirname,'../dist/PoshanLekha_Demo.html'));
  const sets=['samples.json','samples_11.json','samples_22.json','samples_33.json','samples_44.json'];
  let agg={},dig=0,ok=0,n=0;
  for(const s of sets){ const S=JSON.parse(fs.readFileSync(require('path').resolve(__dirname,'../prototype/',s)));
    for(const pg of Object.keys(S)){ const r=await p.evaluate(async ([pg,src])=>{ document.getElementById('page').value=pg; await new Promise(res=>{const img=new Image();img.onload=()=>{processImage(img);setTimeout(res,1500)};img.src=src});
        const res=evalRows(current.rows,pg,true); return res },[pg,S[pg]]);
      for(const k in r){agg[k]=agg[k]||{asked:0,errs:0,caught:0,crit:0,falseAl:0};for(const m in r[k])agg[k][m]+=r[k][m]} n++; } }
  console.log('photos',n); for(const k in agg){const v=agg[k];console.log(k.padEnd(30),'asked',v.asked,'caught',v.caught+'/'+v.errs,'crit',v.crit)}
  await b.close(); })();
