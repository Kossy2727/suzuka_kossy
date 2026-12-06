// Optional manual regression check. Requires playwright and a local Chromium browser.
// Start tools/serve.py first. Screenshots are written only to the specified new folder.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');
const base = process.env.ARCHIVE_TEST_URL || 'http://127.0.0.1:8027/suzuka_kossy/';
if(new URL(base).hostname !== '127.0.0.1') throw Error('Use the loopback preview');
const dest = process.argv[2];
if(!dest || fs.existsSync(dest)) throw Error('Specify a new screenshot directory');
fs.mkdirSync(dest,{recursive:true});

async function run() {
  const browser = await chromium.launch({channel:process.env.ARCHIVE_BROWSER || 'msedge',headless:true});
  try {
    for(const [device,width,height] of [['desktop',1440,960],['mobile',390,844],['tablet',768,1024],['narrow',320,720]]) {
      const page = await browser.newPage({viewport:{width,height}, reducedMotion:'reduce',deviceScaleFactor:1});
      const errors=[]; page.on('pageerror',err=>errors.push(err.message));
      assert.equal((await page.goto(base)).status(),200);
      await page.locator('#cover-art').evaluate(el=>el.decode());
      await page.evaluate(()=>document.fonts.ready);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      const menu=page.getByRole('button',{name:'目次'});
      await menu.focus();await page.keyboard.press('Enter');
      assert(await page.locator('#menu-dialog').isVisible());
      await page.keyboard.press('Escape');
      assert(await menu.evaluate(el=>document.activeElement===el));
      await menu.click();await page.locator('#menu-dialog').getByRole('link',{name:'六年間の年譜'}).click();
      assert(page.url().endsWith('#years'));
      const frame=page.frameLocator('iframe.module');
      await frame.getByRole('button',{name:'2026年度 高校三年'}).click();
      assert.equal(await frame.locator('#year').innerText(),'2026');
      await frame.getByRole('button',{name:'2021年度 中学一年'}).click();
      await page.locator('#credit').click();assert(await page.locator('#credit-dialog').isVisible());await page.keyboard.press('Escape');
      await page.evaluate(()=>{document.activeElement.blur();scrollTo(0,0)});
      // Keep the pointer outside the year selector in both captures. Scrolling
      // an iframe under a stationary pointer can otherwise activate :hover.
      await page.mouse.move(0,0);
      await page.screenshot({path:path.join(dest,device+'.png'),animations:'disabled'});
      const before = await frame.locator('.spread').screenshot();
      // Compare the existing module after adding a separate published project to a temporary source copy.
      if(process.env.ARCHIVE_ADDITION_URL) {
        await page.goto(process.env.ARCHIVE_ADDITION_URL);
        assert(await page.locator('#probe').count());
        const after=await page.frameLocator('iframe.module').first().locator('.spread').screenshot();
        assert(before.equals(after),'Existing year view changed at '+width+'px');
      }
      await page.goto(base+'modules/years/');
      assert.equal(await page.locator('#year-list li').count(),6);
      await page.getByRole('button',{name:'目次'}).click();
      await page.locator('#menu-dialog').getByRole('link',{name:'表紙'}).click();
      assert.equal(new URL(page.url()).pathname,new URL(base).pathname);
      assert.deepEqual(errors,[]); await page.close();
      console.log(device+' '+width+'px: layout, menu, years, direct navigation OK');
    }
    const page=await browser.newPage();
    await page.goto(base+'dev/editor.html');
    const title=page.locator('[data-key=title]');
    const original=await title.inputValue();
    await title.fill('編集の確認');await page.getByRole('button',{name:'下書きをプレビュー'}).click();
    await page.frameLocator('iframe').getByRole('heading',{name:'編集の確認'}).waitFor();
    const waitDownload=page.waitForEvent('download');
    await page.getByRole('button',{name:'一括バックアップ'}).click();
    const download=await waitDownload;
    assert.equal(download.suggestedFilename(),'archive-settings.json');
    await page.getByRole('button',{name:'読み込み時の設定に戻す'}).click();
    assert.equal(await title.inputValue(),original);
    await page.locator('#import').setInputFiles({name:'archive-settings.json',mimeType:'application/json',buffer:fs.readFileSync(await download.path())});
    await page.waitForFunction(()=>document.querySelector('[data-key=title]').value==='編集の確認');
    await page.goto(base+'dev/lab.html');
    const range = await page.request.get(base+'dev/sample.mp4',{headers:{Range:'bytes=8-31'}});
    assert.equal(range.status(),206);
    assert.equal((await range.body()).length,24);
    const loaded=[];page.on('request',r=>loaded.push(new URL(r.url()).pathname));
    await page.reload(); await page.locator('#samples button').first().waitFor();
    assert(!loaded.some(p=>/\.(pdf|wav|mp4|webp)$/.test(p)));
    for(const [label,tag] of [['表紙を拡大','img'],['動画を再生','video'],['音声を再生','audio'],['PDFを開く','iframe']]) {
      await page.getByRole('button',{name:label}).click();
      const el=page.locator('dialog '+tag);await el.waitFor();
      if(tag==='img') await el.evaluate(img=>img.decode());
      if(tag==='video'||tag==='audio'){
        assert(await el.evaluate(v=>v.paused && !v.autoplay));
        await el.evaluate(async v=>{await v.play();v.pause()});
      }
      if(tag==='iframe') assert.equal((await page.request.get(await el.getAttribute('src'))).status(),200);
      await page.locator('dialog button').click();
    }
    console.log('Draft, reset, import/export, lazy loading, image, MP4, WAV and PDF checks OK');
  } finally {await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
