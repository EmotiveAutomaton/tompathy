/* Isolated local browser, one disposable editor instance and generated examples only. */
const assert = require("node:assert/strict");
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const { chromium } = require("playwright");
const fs = require("node:fs");
const crypto = require("node:crypto");
(async()=>{
 const rules=process.argv.includes("--rules-only");
 const child=spawn(".local/readers-venv/Scripts/python.exe",["-B","scripts/w39_dec19c_editor.py","--port","0",...(rules?["--rules-only"]:[])],{windowsHide:true,stdio:["ignore","pipe","inherit"]});
 let browser;
 try{
   const url=await Promise.race([once(child.stdout,"data").then(([d])=>String(d).trim()),once(child,"exit").then(()=>{throw Error("server stopped")})]);
   assert.match(url,/^http:\/\/127\.0\.0\.1:\d+\/$/);
   const raw=await (await fetch(url+"practice")).json();
   assert.equal(raw.cases.length,24);
   if(rules){
     assert.equal(raw.scores,null);assert.equal(raw.model,null);
   }else{
     const receipt=JSON.parse(fs.readFileSync("docs/exchange/r42/dec19c/block-182/results/TP235-fit.json"));
     const demo=fs.readFileSync(".local/week-20261129/cards/TP235-fit/demo.json");
     assert.equal(crypto.createHash("sha256").update(demo).digest("hex"),receipt.aggregate.demo);
     assert.deepEqual(raw.scores,JSON.parse(demo).scores);
     assert.equal(raw.model,receipt.aggregate.head);
     assert.equal(raw.scores.length,24);
   }
   assert.equal((await fetch(url+"../.local/")).status,404);
   browser=await chromium.launch({headless:true,channel:"chrome",args:["--disable-gpu"]});
   const page=await browser.newPage({viewport:{width:1180,height:960}});
   const errors=[];
   page.on("pageerror",e=>errors.push(e.message));
   page.on("console",e=>{if(e.type()==="error")errors.push(e.text())});
   await page.route("**/*",r=>{if(!r.request().url().startsWith(url)){errors.push("outbound");return r.abort();}return r.continue();});
   await page.goto(url);
   const press=async id=>{await page.locator(id).focus();await page.keyboard.press("Enter")};
   const val=id=>page.locator(id).innerText();
   await page.locator(".candidate").first().waitFor();
   for(let i=0;i<24;i++){
     await page.selectOption("#case",String(i));
     assert.equal(await val("#preview"),raw.cases[i].menu[1]);
     const rates=await page.locator(".candidate em").allTextContents();
     if(rules){
       assert.deepEqual(rates,Array(5).fill("—"));assert.equal(await val("#raw"),"Forecast unavailable");
     }else{
       assert.deepEqual(rates,raw.scores[i].slice(1).map(p=>(100*p).toFixed(1)+"%"));
       const best=raw.scores[i].indexOf(Math.max(...raw.scores[i]));
       assert.equal(await val("#raw"),(best?raw.cases[i].menu[best-1]:"Dismiss all five")+" · "+(100*raw.scores[i][best]).toFixed(1)+"%");
     }
   }
   await press("#reset");
   fs.mkdirSync(".local/week-20261129/week42/dec19c",{recursive:true});
   const capture=".local/week-20261129/week42/dec19c/editor-contrast-"+(rules?"rules":"fit");
   await page.screenshot({path:capture+".png",fullPage:true});
   const first=await val("#raw");
   for(const k of [0,4,2,1]){
     await press('[data-step="'+k+'"]');
     assert.equal(await val("#preview"),raw.cases[0].menu[k]);
   }
   await press("#pressure");assert.equal(await val("#preview"),raw.cases[0].menu[1]);
   await page.locator(".candidate").nth(3).click();assert(await page.isDisabled("#apply"));
   await press("#reverse");assert.equal(await val("#preview"),"I can take this on.");
   assert.equal(await val("#raw"),first);
   await press("#apply");assert.equal(await val("#current"),"I can take this on.");
   await press("#undo");assert.equal(await val("#current"),"I can't take this on.");
   await press("#withdraw");assert(await page.isDisabled("#apply"));
   await press("#ask");assert(await page.isEnabled("#apply"));
   await page.check("#omit");assert(await page.isDisabled("#apply"));
   await page.uncheck("#omit");await press("#apply");await press("#reject");assert.equal(await val("#current"),raw.cases[0].draft);
   await press("#reverse");await page.reload();await page.locator(".candidate").first().waitFor();
   assert.equal(await val("#preview"),raw.cases[0].menu[1]);
   assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);
   await page.setViewportSize({width:390,height:844});
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   await page.screenshot({path:capture+"-mobile.png",fullPage:true});
   assert.deepEqual(errors,[]);
   console.log(browser.version(),raw.mode,"24 menus passed. Undo, missing option, role changes, keyboard, isolation and reload passed.");
 }finally{
   if(browser)await browser.close();
   if(child.exitCode===null)child.kill();
 }
})().catch(e=>{console.error(e);process.exitCode=1});
